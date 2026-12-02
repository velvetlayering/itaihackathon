"""Simulation of vans that carry out a plan on a changing road network.

Time moves in exact pieces: to the end of a road, to the end of a stop or to
the next road event. The final metrics therefore do not depend on the size of
the time step used by the animation.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field, replace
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
from rebalancer.planning.problem import PlanningProblem

_EPS = 1e-9


@dataclass
class SimEvent:
    at_min: float
    kind: str
    message: str


@dataclass(frozen=True)
class VisitedStop:
    """A finished drive to a stop, as it really happened."""

    stop: Stop
    nodes: tuple[str, ...]
    minutes: float
    km: float
    arrive_min: float
    load_after: int
    road_ids: tuple[str, ...] = ()  # in driving order; the edge_ids of benchmark v2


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
    load: int = 0
    legs: deque[RouteLeg] = field(default_factory=deque)  # work still to do
    path: deque[tuple[str, str]] | None = None  # (road id, next place) of legs[0]
    road: Road | None = None
    heading: str = ""  # end of the current road
    driven_km: float = 0.0  # progress on the current road
    service_left: float = 0.0
    km: float = 0.0
    finish_min: float = 0.0
    done: list[VisitedStop] = field(default_factory=list)
    # The drive since the last stop
    trace: list[str] = field(default_factory=list)
    trace_roads: list[str] = field(default_factory=list)
    drive_start_min: float = 0.0
    drive_start_km: float = 0.0

    @property
    def idle(self) -> bool:
        return not self.legs and self.road is None and self.service_left <= _EPS

    @property
    def status(self) -> str:
        if self.road is not None:
            return "driving"
        if self.service_left > _EPS:
            return "serving"
        return "done" if not self.legs else "waiting"


class Simulation:
    """Runs one scenario.

    With `auto_reoptimise` both replanning stages run at once. Without it,
    stage 1 runs at once, `pending_reoptimise` becomes
    True and `advance` stops early, so the interface can show the detour first
    and then call `reoptimise()`.
    """

    def __init__(
        self,
        scenario: Scenario,
        plan: Plan,
        algorithm: str = "sa",
        seed: int = 0,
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
        self.conditions = RoadConditions(scenario.slot, set(scenario.closed_roads))
        self.vans = [
            SimVan(van.id, van.start, van.capacity, trace=[van.start])
            for van in scenario.vans
        ]
        self.unserved = list(plan.unserved)
        self.events: list[SimEvent] = []
        self.replans: list[ReplanResult] = []
        self.comparison: Comparison | None = None
        # One entry per van and replan, in the reroute-log format of the
        # benchmark v2 visualizer
        self.reroutes: list[dict] = []
        self._previous_routes: dict[str, tuple[str | None, list[str]]] = {}
        self._last_closed_edges: set[str] = set()
        self._reroute_start = 0
        self._idle_at_closure: set[str] = set()
        self.pending_reoptimise = False
        self.replan_count = 0
        self._finish_logged = False
        self._agenda = deque(sorted(scenario.events, key=lambda event: event.at_min)
                             if scripted_events else [])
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
        node, clock, load = state.node, self.now + state.ready_min, van.load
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
            finish = arrive + self.scenario.service_min
            load += leg.stop.delta
            result.append(PlannedStop(leg.stop, nodes, minutes, km, arrive, finish, load))
            node, clock = leg.stop.zone, finish
        return result

    def projection(self) -> Projection:
        km = makespan = 0.0
        dropped = 0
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
            dropped -= sum(item.stop.delta for item in stops if item.stop.delta < 0)
        lacking = -sum(amount for amount in self.remaining_imbalance.values() if amount < 0)
        return Projection(km, makespan, lacking - dropped)

    # ------------------------------------------------------------------
    # Time
    # ------------------------------------------------------------------

    def advance(self, minutes: float) -> None:
        end = self.now + max(0.0, minutes)
        while not self.finished and self.now < end - _EPS:
            until = min(end, self._agenda[0].at_min) if self._agenda else end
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
            left = sum(abs(amount) for amount in self.remaining_imbalance.values())
            result = "all zones are balanced" if not left else f"remaining imbalance: {left}"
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
                    van.driven_km = 0.0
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
                van.trace_roads.append(road_id)
            else:
                self._serve(van, clock)

    def _serve(self, van: SimVan, clock: float) -> None:
        stop = van.legs.popleft().stop
        van.path = None
        van.load += stop.delta
        self.inventory[stop.zone] = self.inventory.get(stop.zone, 0) - stop.delta
        van.service_left = self.scenario.service_min
        van.finish_min = clock
        van.done.append(
            VisitedStop(
                stop=stop,
                nodes=tuple(van.trace),
                minutes=clock - van.drive_start_min,
                km=van.km - van.drive_start_km,
                arrive_min=clock,
                load_after=van.load,
                road_ids=tuple(van.trace_roads),
            )
        )
        van.trace = [van.node]
        van.trace_roads = []
        van.drive_start_min = clock + self.scenario.service_min
        van.drive_start_km = van.km
        action = "picked up" if stop.delta > 0 else "dropped off"
        name = self.city.places[stop.zone].name
        self._log("stop", f"{van.id} {action} {abs(stop.delta)} at {name}.", clock)

    # ------------------------------------------------------------------
    # Road events
    # ------------------------------------------------------------------

    def close_roads(self, road_ids: list[str]) -> None:
        """Close all directions together. Vans already on an edge finish it."""
        closed = set(road_ids) - self.conditions.closed
        if not closed:
            return
        before = self.projection()
        self.conditions.closed.update(closed)
        names = sorted({self.city.roads[road_id].name for road_id in closed})
        cause = "Closed: " + ", ".join(names)
        self._log("closure", cause)
        self._roads_changed(closed, cause, before)

    def _run_due_events(self) -> bool:
        closed = []
        while self._agenda and self._agenda[0].at_min <= self.now + _EPS:
            closed.append(self._agenda.popleft().road_id)
        if closed:
            self.close_roads(closed)
        return bool(closed)

    # ------------------------------------------------------------------
    # Replanning
    # ------------------------------------------------------------------

    def _van_state(self, van: SimVan) -> VanState:
        if van.road is not None:
            share_left = 1 - van.driven_km / van.road.km
            ready = share_left * self.conditions.travel_minutes(van.road)
            return VanState(van.id, van.heading, van.capacity, van.load, ready)
        return VanState(van.id, van.node, van.capacity, van.load, van.service_left)

    def current_problem(self) -> PlanningProblem:
        """The rest of the work as a new planning problem that starts now."""
        return PlanningProblem(
            imbalance=self.remaining_imbalance,
            vans=[
                replace(self._van_state(van), available=van.id not in self._idle_at_closure)
                for van in self.vans
            ],
            horizon_min=max(0.0, self.scenario.horizon_min - self.now),
            service_min=self.scenario.service_min,
            paths=PathFinder(self.city, self.conditions),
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

    def _roads_changed(self, road_ids: set[str], cause: str, before: Projection) -> None:
        affected = [van.id for van in self.vans if road_ids.intersection(self.remaining_roads(van))]
        if not affected:
            self._log("info", "No remaining route uses a closed road.")
            return

        # v2 replays a van without waiting. Reassigning an already idle van
        # would shift its recorded departure back to its previous stop.
        self._idle_at_closure = {van.id for van in self.vans if van.idle}
        self._previous_routes = self._route_snapshot()
        self._last_closed_edges = road_ids
        self._reroute_start = len(self.reroutes)
        started = perf_counter()
        problem = self.current_problem()  # runs A* on the changed map
        plan, stops_changed = detour(problem, self._remaining_stops())
        milliseconds = (perf_counter() - started) * 1000
        self._apply_plan(plan)
        self._log_reroutes()
        self.unserved = list(plan.unserved)
        vans = ", ".join(affected)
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
            self._log_reroutes()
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

    def _route_snapshot(self) -> dict[str, tuple[str | None, list[str]]]:
        return {
            van.id: (van.legs[0].stop.zone if van.legs else None, self.remaining_roads(van))
            for van in self.vans
        }

    def _log_reroutes(self) -> None:
        """Record the change from the original route through the latest replan."""
        del self.reroutes[self._reroute_start:]
        updated = self._route_snapshot()
        for van in self.vans:
            next_zone, roads = updated[van.id]
            old_zone, old_roads = self._previous_routes[van.id]
            if (next_zone, roads) == (old_zone, old_roads):
                continue
            self.reroutes.append({
                "at_minute": self.now,
                "truck_id": van.id,
                "node_id": van.heading if van.road is not None else van.node,
                "station_id": self.scenario.station_ids.get(next_zone or ""),
                "closed_edge_ids": sorted(self._last_closed_edges.intersection(old_roads)),
                "old_edge_ids": old_roads,
                "new_edge_ids": roads,
            })

    def _apply_plan(self, plan: Plan) -> None:
        routes = {route.van_id: route for route in plan.routes}
        for van in self.vans:
            van.legs = deque(routes[van.id].legs)
            van.path = None

    def _log(self, kind: str, message: str, at_min: float | None = None) -> None:
        self.events.append(SimEvent(self.now if at_min is None else at_min, kind, message))
