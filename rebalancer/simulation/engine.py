"""Simulation of vans that carry out a plan on a changing road network.

Time moves in exact pieces: to the end of a road, to the end of a stop or to
the next road event. The final metrics therefore do not depend on the size of
the time step used by the animation.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field, replace
from math import inf
from time import perf_counter

from rebalancer.city.pathfinding import PathFinder
from rebalancer.city.traffic import RoadConditions
from rebalancer.core.models import Plan, Road, RouteLeg, Scenario, Stop, VanState
from rebalancer.optimization.replanning import (
    REPLAN_EFFORT,
    ReplanResult,
    detour,
    reoptimise,
)
from rebalancer.planning.problem import PlanningProblem, stop_minutes
from rebalancer.simulation.accidents import Accident, draw_accidents, jam_multipliers

_EPS = 1e-9


@dataclass
class SimEvent:
    at_min: float
    kind: str  # stop, closure, reopening, accident, cleared, uturn, detour, replan, info, finish
    message: str


@dataclass(frozen=True)
class VisitedStop:
    """A finished drive to a stop, as it really happened (U-turns included)."""

    stop: Stop
    nodes: tuple[str, ...]
    minutes: float
    km: float
    arrive_min: float
    load_after: int


@dataclass(frozen=True)
class PlannedStop:
    """A future stop with times that use the current road conditions."""

    stop: Stop
    nodes: tuple[str, ...]
    minutes: float
    km: float
    arrive_min: float
    finish_min: float
    load_after: int


@dataclass(frozen=True)
class Projection:
    """Expected final result if nothing else changes."""

    km: float
    makespan_min: float
    missing: int
    uncollected: int = 0


@dataclass
class Comparison:
    """Effect of the latest road event: before, after stage 1, after stage 2."""

    cause: str
    before: Projection
    detour: Projection
    final: Projection | None = None
    accepted: bool = False


@dataclass
class SimVan:
    id: str
    node: str  # last place reached
    capacity: int
    max_km: float = inf
    shift_min: float = inf
    load: int = 0  # charged scooters
    low: int = 0  # low-battery scooters, always on the way to the depot
    legs: deque[RouteLeg] = field(default_factory=deque)  # work still to do
    path: deque[tuple[str, str]] | None = None  # (road id, next place) of legs[0]
    road: Road | None = None
    heading: str = ""  # end of the current road
    driven_km: float = 0.0  # progress on the current road
    turning_back: bool = False
    service_left: float = 0.0
    km: float = 0.0
    finish_min: float = 0.0
    done: list[VisitedStop] = field(default_factory=list)
    # The drive since the last stop
    trace: list[str] = field(default_factory=list)
    drive_start_min: float = 0.0
    drive_start_km: float = 0.0

    @property
    def idle(self) -> bool:
        return not self.legs and self.road is None and self.service_left <= _EPS

    @property
    def status(self) -> str:
        if self.turning_back:
            return "turning back"
        if self.road is not None:
            return "driving"
        if self.service_left > _EPS:
            return "serving"
        return "done" if not self.legs else "waiting"


class Simulation:
    """Runs one scenario.

    With `auto_reoptimise` both replanning stages run at once (benchmarks and
    day mode). Without it, stage 1 runs at once, `pending_reoptimise` becomes
    True and `advance` stops early, so the interface can show the detour first
    and then call `reoptimise()`.
    """

    def __init__(
        self,
        scenario: Scenario,
        plan: Plan,
        algorithm: str = "sa",
        seed: int = 0,
        random_accidents: bool = False,
        scripted_events: bool = True,
        auto_reoptimise: bool = True,
        replan_effort: float = REPLAN_EFFORT,
    ) -> None:
        self.scenario = scenario
        self.city = scenario.city
        self.algorithm = algorithm
        self.seed = seed
        self.auto_reoptimise = auto_reoptimise
        self.replan_effort = replan_effort
        self.now = 0.0
        self.inventory = {zone: scenario.current.get(zone, 0) for zone in self.city.zones}
        self.remaining_collect = dict(scenario.collect)
        self.conditions = RoadConditions(scenario.slot, set(scenario.closed_roads))
        self.vans = [
            SimVan(
                van.id, van.start, van.capacity, van.max_km, van.shift_min, trace=[van.start]
            )
            for van in scenario.vans
        ]
        self.unserved = list(plan.unserved)
        self.events: list[SimEvent] = []
        self.replans: list[ReplanResult] = []
        self.comparison: Comparison | None = None
        self.pending_reoptimise = False
        self.replan_count = 0
        self._active_accidents: list[Accident] = []
        self._finish_logged = False
        self._agenda = self._build_agenda(random_accidents, scripted_events)
        self._apply_plan(plan)

    # ------------------------------------------------------------------
    # Public state
    # ------------------------------------------------------------------

    @property
    def finished(self) -> bool:
        return all(van.idle for van in self.vans)

    @property
    def total_km(self) -> float:
        return sum(van.km for van in self.vans)

    @property
    def makespan_min(self) -> float:
        return max((van.finish_min for van in self.vans), default=0.0)

    @property
    def remaining_imbalance(self) -> dict[str, int]:
        target = self.scenario.target
        zones = set(self.scenario.current) | set(target)
        diff = {z: self.inventory.get(z, 0) - target.get(z, 0) for z in sorted(zones)}
        return {zone: amount for zone, amount in diff.items() if amount}

    def schedule(self, van: SimVan) -> list[PlannedStop]:
        """Future stops of a van, starting from its exact position."""
        state = self._van_state(van)
        node, clock = state.node, self.now + state.ready_min
        load = van.load + van.low
        result = []
        for index, leg in enumerate(van.legs):
            if index == 0 and van.path is not None:
                roads = [road_id for road_id, _ in van.path]
                nodes = (node, *(place for _, place in van.path))
            else:
                roads, nodes = list(leg.path.road_ids), leg.path.nodes
            minutes = sum(self.conditions.travel_minutes(self.city.roads[r]) for r in roads)
            km = sum(self.city.roads[r].km for r in roads)
            arrive = clock + minutes
            finish = arrive + self._stop_minutes(leg.stop)
            load += leg.stop.delta + leg.stop.collect
            result.append(PlannedStop(leg.stop, nodes, minutes, km, arrive, finish, load))
            node, clock = leg.stop.zone, finish
        return result

    def projection(self) -> Projection:
        km = makespan = 0.0
        dropped = collected = 0
        for van in self.vans:
            stops = self.schedule(van)
            km += van.km + sum(stop.km for stop in stops)
            if van.road is not None:
                km += van.road.km - van.driven_km
            if stops:
                finish = stops[-1].finish_min
            elif van.idle:
                finish = van.finish_min
            else:
                finish = self.now + self._van_state(van).ready_min
            makespan = max(makespan, finish)
            for item in stops:
                if item.stop.zone != self.scenario.depot:
                    dropped -= min(0, item.stop.delta)
                    collected += item.stop.collect
        uncollected = sum(self.remaining_collect.values()) - collected
        lacking = -sum(amount for amount in self.remaining_imbalance.values() if amount < 0)
        return Projection(km, makespan, lacking - dropped, uncollected)

    def _stop_minutes(self, stop: Stop) -> float:
        scenario = self.scenario
        return stop_minutes(
            stop, scenario.depot, scenario.service_min, scenario.service_per_scooter_min
        )

    @property
    def accident_roads(self) -> list[str]:
        return sorted({accident.road_id for accident in self._active_accidents})

    # ------------------------------------------------------------------
    # Time
    # ------------------------------------------------------------------

    def advance(self, minutes: float) -> None:
        end = self.now + max(0.0, minutes)
        while not self.finished and self.now < end - _EPS:
            until = min(end, self._agenda[0][0]) if self._agenda else end
            logged = len(self.events)
            for van in self.vans:
                self._move(van, until - self.now)
            # Vans move one by one, but the log must follow the clock.
            self.events[logged:] = sorted(self.events[logged:], key=lambda e: e.at_min)
            self.now = until
            if not self.finished and self._run_due_events() and self.pending_reoptimise:
                break
        if self.finished and not self._finish_logged:
            self._finish_logged = True
            self.pending_reoptimise = False
            left = self.projection()
            result = "all deficits are covered"
            if left.missing:
                result = f"missing scooters: {left.missing}"
            if left.uncollected:
                result += f", not collected: {left.uncollected}"
            self._log(
                "finish",
                f"Work finished: {self.total_km:.1f} km in {self.makespan_min:.1f} min, {result}.",
                self.makespan_min,
            )

    def run_to_end(self) -> None:
        while not self.finished:
            self.advance(60.0)
        self.advance(0.0)  # also logs the finish of a plan without any work

    def _move(self, van: SimVan, minutes: float) -> None:
        clock, left = self.now, minutes
        while left > _EPS:
            if van.service_left > _EPS:
                used = min(left, van.service_left)
                van.service_left -= used
                clock, left = clock + used, left - used
                if van.service_left <= _EPS:
                    van.service_left = 0.0
                    van.finish_min = clock
            elif van.road is not None:
                speed = van.road.km / self.conditions.travel_minutes(van.road)
                needed = (van.road.km - van.driven_km) / speed
                used = min(left, needed)
                van.driven_km += used * speed
                van.km += used * speed
                clock, left = clock + used, left - used
                if used >= needed - _EPS:
                    van.node, van.road = van.heading, None
                    van.driven_km, van.turning_back = 0.0, False
                    van.finish_min = clock
                    van.trace.append(van.node)
            elif not van.legs:
                return
            elif van.path is None:
                leg = van.legs[0]
                van.path = deque(zip(leg.path.road_ids, leg.path.nodes[1:]))
            elif van.path:
                road_id, van.heading = van.path.popleft()
                van.road, van.driven_km = self.city.roads[road_id], 0.0
            else:
                self._serve(van, clock)

    def _serve(self, van: SimVan, clock: float) -> None:
        stop = van.legs.popleft().stop
        van.path = None
        if stop.zone == self.scenario.depot:
            stop = Stop(stop.zone, -van.load, -van.low)  # everything is unloaded
        elif stop.collect:
            self.remaining_collect[stop.zone] -= stop.collect
        van.load += stop.delta
        van.low += stop.collect
        self.inventory[stop.zone] = self.inventory.get(stop.zone, 0) - stop.delta
        van.service_left = self._stop_minutes(stop)
        van.finish_min = clock
        van.done.append(
            VisitedStop(
                stop=stop,
                nodes=tuple(van.trace),
                minutes=clock - van.drive_start_min,
                km=van.km - van.drive_start_km,
                arrive_min=clock,
                load_after=van.load + van.low,
            )
        )
        van.trace = [van.node]
        van.drive_start_min = clock + van.service_left
        van.drive_start_km = van.km
        name = self.city.places[stop.zone].name
        if stop.zone == self.scenario.depot:
            text = f"{van.id} unloaded {stop.handled} at the depot."
        else:
            actions = []
            if stop.delta:
                verb = "picked up" if stop.delta > 0 else "dropped off"
                actions.append(f"{verb} {abs(stop.delta)}")
            if stop.collect:
                actions.append(f"collected {stop.collect} low-battery")
            text = f"{van.id} {' and '.join(actions)} at {name}."
        self._log("stop", text, clock)

    # ------------------------------------------------------------------
    # Road events
    # ------------------------------------------------------------------

    def close_road(self, road_id: str, reason: str = "accident") -> None:
        road = self.city.roads[road_id]
        if road_id in self.conditions.closed:
            return
        before = self.projection()
        self.conditions.closed.add(road_id)
        cause = f"{road.name} is closed ({reason})."
        self._log("closure", cause)
        for van in self.vans:
            if van.road is not None and van.road.id == road_id and not van.turning_back:
                self._turn_back(van)
        self._roads_changed({road_id}, worse=True, cause=cause, before=before)

    def open_road(self, road_id: str) -> None:
        if road_id not in self.conditions.closed:
            return
        before = self.projection()
        self.conditions.closed.remove(road_id)
        cause = f"{self.city.roads[road_id].name} is open again."
        self._log("reopening", cause)
        self._roads_changed({road_id}, worse=False, cause=cause, before=before)

    def _turn_back(self, van: SimVan) -> None:
        """The van returns to the place from which it entered the closed road."""
        previous = van.road.other(van.heading)
        name = self.city.places[previous].name
        self._log("uturn", f"{van.id} turns back to {name}.")
        if van.driven_km <= _EPS:
            van.road, van.driven_km = None, 0.0
        else:
            van.driven_km = van.road.km - van.driven_km
            van.turning_back = True
        van.heading = previous

    def _build_agenda(
        self, random_accidents: bool, scripted_events: bool
    ) -> deque[tuple[float, str, object]]:
        agenda: list[tuple[float, str, object]] = []
        if scripted_events:
            agenda += [(event.at_min, "script", event) for event in self.scenario.events]
        if random_accidents:
            for accident in draw_accidents(
                self.city, self.scenario.slot, self.scenario.horizon_min, self.seed
            ):
                agenda.append((accident.start_min, "accident", accident))
                agenda.append((accident.end_min, "clear", accident))
        return deque(sorted(agenda, key=lambda item: item[0]))

    def _run_due_events(self) -> bool:
        happened = False
        while self._agenda and self._agenda[0][0] <= self.now + _EPS:
            _, kind, item = self._agenda.popleft()
            happened = True
            if kind == "script":
                if item.action == "close":
                    self.close_road(item.road_id, item.reason)
                else:
                    self.open_road(item.road_id)
                continue
            name = self.city.roads[item.road_id].name
            projection = self.projection()
            before = self.conditions.jams
            if kind == "accident":
                self._active_accidents.append(item)
                cause = f"Accident on {name}: traffic jam around it."
                self._log("accident", cause)
            else:
                self._active_accidents.remove(item)
                cause = f"The accident on {name} is cleared."
                self._log("cleared", cause)
            after = jam_multipliers(self.city, self._active_accidents)
            self.conditions.jams = after
            changed = {
                road_id
                for road_id in before.keys() | after.keys()
                if before.get(road_id, 1.0) != after.get(road_id, 1.0)
            }
            self._roads_changed(
                changed, worse=kind == "accident", cause=cause, before=projection
            )
        return happened

    # ------------------------------------------------------------------
    # Replanning
    # ------------------------------------------------------------------

    def _van_state(self, van: SimVan) -> VanState:
        node, ready, committed_km = van.node, van.service_left, 0.0
        if van.road is not None:
            committed_km = van.road.km - van.driven_km
            share_left = committed_km / van.road.km
            node, ready = van.heading, share_left * self.conditions.travel_minutes(van.road)
        return VanState(
            van.id,
            node,
            van.capacity,
            van.load,
            ready,
            van.low,
            max_km=max(0.0, van.max_km - van.km - committed_km),
            limit_min=max(0.0, van.shift_min - self.now),
        )

    def current_problem(self) -> PlanningProblem:
        """The rest of the work as a new planning problem that starts now."""
        return PlanningProblem(
            imbalance=self.remaining_imbalance,
            vans=[self._van_state(van) for van in self.vans],
            horizon_min=max(0.0, self.scenario.horizon_min - self.now),
            service_min=self.scenario.service_min,
            paths=PathFinder(self.city, self.conditions),
            service_per_scooter_min=self.scenario.service_per_scooter_min,
            depot=self.scenario.depot,
            collect=dict(self.remaining_collect),
            weights=self.scenario.weights,
        )

    def _remaining_stops(self) -> list[list[Stop]]:
        return [[leg.stop for leg in van.legs] for van in self.vans]

    def remaining_roads(self, van: SimVan) -> list[str]:
        """Roads the van still plans to enter, in driving order."""
        legs = list(van.legs)
        roads = []
        if van.path is not None:
            roads += [road_id for road_id, _ in van.path]
            legs = legs[1:]
        for leg in legs:
            roads += leg.path.road_ids
        return roads

    def _roads_changed(
        self, road_ids: set[str], worse: bool, cause: str, before: Projection
    ) -> None:
        if self.finished:
            return
        affected = [
            van.id
            for van in self.vans
            if van.turning_back
            or road_ids & set(self.remaining_roads(van))
            or (van.road is not None and van.road.id in road_ids)
        ]
        # Worse roads that nobody plans to use cannot make the plan worse.
        # Better roads may help any van, and may reconnect zones.
        if worse and not affected:
            self._log("info", "No van route is affected, so the plan stays the same.")
            return

        started = perf_counter()
        problem = self.current_problem()  # runs A* on the changed map
        plan, stops_changed = detour(problem, self._remaining_stops())
        milliseconds = (perf_counter() - started) * 1000
        self._apply_plan(plan)
        self.unserved = list(plan.unserved)
        vans = ", ".join(affected) if affected else "all vans"
        duration = f"{milliseconds:.0f} ms" if milliseconds >= 1 else "less than 1 ms"
        text = f"New A* paths for {vans} in {duration}."
        if stops_changed:
            text += " Some stops changed too: the old ones broke a limit or were cut off."
        self._log("detour", text)
        self.comparison = Comparison(cause, before, self.projection())

        self.pending_reoptimise = True
        if self.auto_reoptimise:
            self.reoptimise()

    def reoptimise(self) -> ReplanResult | None:
        """Stage 2 of replanning. Does nothing when no replan is pending."""
        if not self.pending_reoptimise:
            return None
        self.pending_reoptimise = False
        self.replan_count += 1
        started = perf_counter()
        result = reoptimise(
            self.current_problem(),
            self._remaining_stops(),
            self.algorithm,
            seed=self.seed + self.replan_count,
            effort=self.replan_effort,
        )
        # Include the A* searches that build the new problem.
        result = replace(result, runtime_s=perf_counter() - started)
        self.replans.append(result)
        if result.accepted:
            self._apply_plan(result.plan)
            self.unserved = list(result.plan.unserved)
            text = (
                f"Full replan accepted: remaining distance {result.detour_km:.1f} km "
                f"becomes {result.new_km:.1f} km"
            )
            if result.new_missing != result.detour_missing:
                text += (
                    f", missing scooters {result.detour_missing} become {result.new_missing}"
                )
            self._log("replan", f"{text}. It took {result.runtime_s:.1f} s.")
        else:
            self._log(
                "replan",
                f"Full replan found nothing better in {result.runtime_s:.1f} s, "
                "so the detour stays.",
            )
        if self.comparison is not None:
            self.comparison.final = self.projection()
            self.comparison.accepted = result.accepted
        return result

    def _apply_plan(self, plan: Plan) -> None:
        routes = {route.van_id: route for route in plan.routes}
        for van in self.vans:
            van.legs = deque(routes[van.id].legs)
            van.path = None

    def _log(self, kind: str, message: str, at_min: float | None = None) -> None:
        self.events.append(SimEvent(self.now if at_min is None else at_min, kind, message))
