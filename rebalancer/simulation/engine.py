"""Simulation of vans that carry out a plan on a changing road network.

Time moves in exact pieces: to the end of a road, to the end of a stop or to
the next road event. The final metrics therefore do not depend on the size of
the time step used by the animation.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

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
from rebalancer.simulation.accidents import Accident, draw_accidents, jam_multipliers

_EPS = 1e-9


@dataclass
class SimEvent:
    at_min: float
    kind: str  # stop, closure, reopening, accident, cleared, uturn, detour, replan, info, finish
    message: str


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
    turning_back: bool = False
    service_left: float = 0.0
    km: float = 0.0
    finish_min: float = 0.0
    done: list[tuple[float, Stop, int]] = field(default_factory=list)  # time, stop, load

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
        self.conditions = RoadConditions(scenario.slot, set(scenario.closed_roads))
        self.vans = [SimVan(van.id, van.start, van.capacity) for van in scenario.vans]
        self.unserved = list(plan.unserved)
        self.events: list[SimEvent] = []
        self.replans: list[ReplanResult] = []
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
            for van in self.vans:
                self._move(van, until - self.now)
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
                    van.driven_km, van.turning_back = 0.0, False
                    van.finish_min = clock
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
        van.load += stop.delta
        self.inventory[stop.zone] = self.inventory.get(stop.zone, 0) - stop.delta
        van.service_left = self.scenario.service_min
        van.finish_min = clock
        van.done.append((clock, stop, van.load))
        action = "picked up" if stop.delta > 0 else "dropped off"
        name = self.city.places[stop.zone].name
        self._log("stop", f"{van.id} {action} {abs(stop.delta)} at {name}.", clock)

    # ------------------------------------------------------------------
    # Road events
    # ------------------------------------------------------------------

    def close_road(self, road_id: str, reason: str = "accident") -> None:
        road = self.city.roads[road_id]
        if road_id in self.conditions.closed:
            return
        self.conditions.closed.add(road_id)
        self._log("closure", f"{road.name} is closed ({reason}).")
        for van in self.vans:
            if van.road is not None and van.road.id == road_id and not van.turning_back:
                self._turn_back(van)
        self._roads_changed({road_id}, worse=True)

    def open_road(self, road_id: str) -> None:
        if road_id not in self.conditions.closed:
            return
        self.conditions.closed.remove(road_id)
        self._log("reopening", f"{self.city.roads[road_id].name} is open again.")
        self._roads_changed({road_id}, worse=False)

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
            before = self.conditions.jams
            if kind == "accident":
                self._active_accidents.append(item)
                self._log("accident", f"Accident on {name}: traffic jam around it.")
            else:
                self._active_accidents.remove(item)
                self._log("cleared", f"The accident on {name} is cleared.")
            after = jam_multipliers(self.city, self._active_accidents)
            self.conditions.jams = after
            changed = {
                road_id
                for road_id in before.keys() | after.keys()
                if before.get(road_id, 1.0) != after.get(road_id, 1.0)
            }
            self._roads_changed(changed, worse=kind == "accident")
        return happened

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
            vans=[self._van_state(van) for van in self.vans],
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

    def _roads_changed(self, road_ids: set[str], worse: bool) -> None:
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

        problem = self.current_problem()
        plan, stops_changed = detour(problem, self._remaining_stops())
        self._apply_plan(plan)
        self.unserved = list(plan.unserved)
        vans = ", ".join(affected) if affected else "all vans"
        text = f"New A* paths for {vans} in {plan.runtime_s * 1000:.0f} ms."
        if stops_changed:
            text += " Some stops had to change too."
        self._log("detour", text)

        self.pending_reoptimise = True
        if self.auto_reoptimise:
            self.reoptimise()

    def reoptimise(self) -> ReplanResult | None:
        """Stage 2 of replanning. Does nothing when no replan is pending."""
        if not self.pending_reoptimise:
            return None
        self.pending_reoptimise = False
        self.replan_count += 1
        result = reoptimise(
            self.current_problem(),
            self._remaining_stops(),
            self.algorithm,
            seed=self.seed + self.replan_count,
            effort=self.replan_effort,
        )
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
        return result

    def _apply_plan(self, plan: Plan) -> None:
        routes = {route.van_id: route for route in plan.routes}
        for van in self.vans:
            van.legs = deque(routes[van.id].legs)
            van.path = None

    def _log(self, kind: str, message: str, at_min: float | None = None) -> None:
        self.events.append(SimEvent(self.now if at_min is None else at_min, kind, message))
