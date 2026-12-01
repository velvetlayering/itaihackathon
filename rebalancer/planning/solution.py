"""Solution encoding and scoring.

A solution is a set of jobs. One job means "take `qty` scooters from `source`
to `target`". Each assigned job appears in one van route as two tokens:

    +id  pick up the scooters of job id
    -id  drop off the scooters of job id (always later than the pickup)

Neighbouring tokens at the same place become ONE stop. This is an indirect
representation (week 10): the genotype is the token list and the phenotype is
the route with stops and quantities. Jobs never change the totals per zone, so
a move only has to be checked for order, capacity, limits and reachability.

Scooters already on board (during a replan) are jobs without a source. They
have a drop-off token only and must stay in their van.

Shared benchmark rules: a `collect` job brings low-battery scooters to the
depot. A van that reaches the depot unloads everything, so a later drop-off of
charged scooters picked up before that visit is not allowed. Every route ends
with a return to the depot, which costs distance and time but needs no token.
"""

from __future__ import annotations

from dataclasses import dataclass

from rebalancer.core.models import Plan, RouteLeg, Stop, Unserved, VanRoute, VanState
from rebalancer.planning.problem import PlanningProblem

Route = tuple[int, ...]


@dataclass(frozen=True, slots=True)
class Job:
    id: int
    source: str | None
    target: str
    qty: int
    van: int | None = None  # index of the van that already carries the scooters
    collect: bool = False  # low-battery scooters that go to the depot

    @property
    def on_board(self) -> bool:
        return self.source is None


@dataclass(frozen=True, slots=True)
class Solution:
    jobs: dict[int, Job]
    routes: tuple[Route, ...]
    stats: tuple[tuple[float, float], ...]  # (km, finish minute) per van
    unassigned: frozenset[int]
    missing: int  # scooters that deficit zones still lack
    uncollected: int  # low-battery scooters that still have to be collected
    penalty: float  # cost of missing and uncollected scooters

    @property
    def km(self) -> float:
        return sum(km for km, _ in self.stats)

    @property
    def makespan(self) -> float:
        return max((minutes for _, minutes in self.stats), default=0.0)

    @property
    def key(self) -> tuple[float, float]:
        """Goal: lowest cost first, then the shortest longest van time.

        With the default weights this means: fewest missing scooters, then
        shortest distance, then time. The cost is rounded to one metre, so
        floating-point noise does not hide the tie-break on time.
        """
        return (round(self.penalty + self.km, 3), round(self.makespan, 3))


MAKESPAN_WEIGHT = 1e-4  # time only breaks near-ties in the SA energy


def energy(solution: Solution) -> float:
    return solution.penalty + solution.km + MAKESPAN_WEIGHT * solution.makespan


def evaluate_route(
    problem: PlanningProblem, jobs: dict[int, Job], van_index: int, route: Route
) -> tuple[float, float] | None:
    """Return (km, finish minute), or None when the route breaks a constraint.

    An empty route is always allowed. In the middle of the work, a van may be
    too far away to return within its limits, and going home is all it can do.
    """
    van = problem.vans[van_index]
    legs, depot = problem.legs, problem.depot
    per_scooter = problem.service_per_scooter_min
    node, charged, low = van.node, van.load, van.low
    minutes, km = van.ready_min, 0.0
    stop = None
    emptied = False  # the van has already unloaded everything at the depot
    picked: set[int] = set()
    collected: set[int] = set()

    for token in route:
        job = jobs[token] if token > 0 else jobs[-token]
        zone = job.source if token > 0 else job.target
        if zone is None:
            return None
        if zone != stop:
            leg = legs.get((node, zone))
            if leg is None:
                return None
            km += leg[0]
            minutes += leg[1]
            node = stop = zone
            if zone == depot:
                minutes += (charged + low) * per_scooter
                charged = low = 0
                emptied = True
                picked.clear()
            else:
                minutes += problem.service_min

        if job.collect:
            if token > 0:
                low += job.qty
                minutes += job.qty * per_scooter
                collected.add(token)
            elif job.source is None:
                if job.van != van_index:
                    return None
            elif -token not in collected:
                return None  # unloading before collecting
        else:
            minutes += job.qty * per_scooter
            if token > 0:
                charged += job.qty
                picked.add(token)
            else:
                charged -= job.qty
                if job.source is None:
                    if job.van != van_index or emptied:
                        return None
                elif -token not in picked:
                    return None  # not picked up, or already unloaded at the depot
        if charged + low > van.capacity:
            return None

    if depot is not None and (node != depot or charged or low):
        leg = legs.get((node, depot))
        if leg is not None:
            km += leg[0]
            minutes += leg[1] + (charged + low) * per_scooter
        elif route:
            return None
    if route and (minutes > problem.time_limit(van) + 1e-9 or km > van.max_km + 1e-9):
        return None
    return (km, minutes)


def _assemble(
    problem: PlanningProblem,
    jobs: dict[int, Job],
    routes: tuple[Route, ...],
    stats: tuple[tuple[float, float], ...],
) -> Solution:
    assigned = {-token for route in routes for token in route if token < 0}
    dropped = collected = 0
    for job_id in assigned:
        job = jobs[job_id]
        if not job.collect:
            dropped += job.qty
        elif not job.on_board:
            collected += job.qty
    missing = problem.total_deficit - dropped
    uncollected = problem.total_collect - collected
    weights = problem.weights
    return Solution(
        jobs=jobs,
        routes=routes,
        stats=stats,
        unassigned=frozenset(jobs.keys() - assigned),
        missing=missing,
        uncollected=uncollected,
        penalty=weights.missing * missing + weights.uncollected * uncollected,
    )


def make_solution(
    problem: PlanningProblem, jobs: dict[int, Job], routes: tuple[Route, ...]
) -> Solution | None:
    """Build and fully check a solution. Jobs not found in a route are unassigned."""
    stats = []
    for index, route in enumerate(routes):
        result = evaluate_route(problem, jobs, index, route)
        if result is None:
            return None
        stats.append(result)
    return _assemble(problem, jobs, routes, tuple(stats))


def replace_routes(
    problem: PlanningProblem,
    solution: Solution,
    changes: dict[int, Route],
    jobs: dict[int, Job] | None = None,
) -> Solution | None:
    """Copy a solution with some routes changed. Only those are re-evaluated.

    When `jobs` is given, the caller must include every route that holds a
    changed job in `changes`.
    """
    new_jobs = solution.jobs if jobs is None else jobs
    routes, stats = list(solution.routes), list(solution.stats)
    for index, route in changes.items():
        result = evaluate_route(problem, new_jobs, index, route)
        if result is None:
            return None
        routes[index], stats[index] = route, result
    return _assemble(problem, new_jobs, tuple(routes), tuple(stats))


# --------------------------------------------------------------------------
# From the encoded solution to a readable plan
# --------------------------------------------------------------------------


def route_stops(
    problem: PlanningProblem, van: VanState, jobs: dict[int, Job], route: Route
) -> list[Stop]:
    """Merge neighbouring tokens at one place into stops and add the return."""
    stops: list[Stop] = []
    charged, low = van.load, van.low
    for token in route:
        job = jobs[abs(token)]
        zone = job.source if token > 0 else job.target
        if zone == problem.depot:
            if not stops or stops[-1].zone != zone:
                stops.append(Stop(zone, -charged, -low))
                charged = low = 0
            continue
        delta = collect = 0
        if job.collect:
            collect = job.qty
        else:
            delta = job.qty if token > 0 else -job.qty
        charged, low = charged + delta, low + collect
        if stops and stops[-1].zone == zone:
            last = stops[-1]
            stops[-1] = Stop(zone, last.delta + delta, last.collect + collect)
        else:
            stops.append(Stop(zone, delta, collect))

    depot = problem.depot
    if depot is not None:
        node = stops[-1].zone if stops else van.node
        if (node != depot or charged or low) and problem.reachable(node, depot):
            stops.append(Stop(depot, -charged, -low))
    return stops


def build_plan(
    problem: PlanningProblem,
    solution: Solution,
    algorithm: str = "",
    runtime_s: float = 0.0,
) -> Plan:
    routes = []
    for van, route in zip(problem.vans, solution.routes):
        node, clock, load, km = van.node, van.ready_min, van.load + van.low, 0.0
        legs = []
        for stop in route_stops(problem, van, solution.jobs, route):
            path = problem.paths.find(node, stop.zone)
            if path is None:
                raise ValueError(f"No open path from {node} to {stop.zone}")
            arrive = clock + path.minutes
            finish = arrive + problem.stop_minutes(stop)
            load += stop.delta + stop.collect
            legs.append(RouteLeg(stop, path, clock, arrive, finish, load))
            node, clock, km = stop.zone, finish, km + path.km
        routes.append(VanRoute(van.id, van.node, legs, km, clock))
    return Plan(routes, explain_unserved(problem, routes), algorithm, runtime_s)


def explain_unserved(problem: PlanningProblem, routes: list[VanRoute]) -> list[Unserved]:
    """List what the plan leaves undone and why.

    Reasons:
      unreachable     closures cut the zone off from every van
      no_counterpart  the reachable area has no matching surplus or deficit
      limits          a match exists, but no feasible way to move it was found
                      within the time, distance and capacity limits
      on_board        scooters stay in a van because no drop-off was planned
    """
    left = dict(problem.imbalance)
    left_low = dict(problem.collect)
    stuck: list[tuple[str, str, int]] = []  # van id, van node, scooters
    for van, route in zip(problem.vans, routes):
        load = van.load + van.low
        for stop in route.stops:
            load += stop.delta + stop.collect
            if stop.zone != problem.depot:
                left[stop.zone] = left.get(stop.zone, 0) - stop.delta
                left_low[stop.zone] = left_low.get(stop.zone, 0) - stop.collect
        if load:
            stuck.append((van.id, van.node, load))

    result = [Unserved(van_id, load, "on_board") for van_id, _, load in stuck]
    remaining = {zone: amount for zone, amount in left.items() if amount != 0}

    # Group the remaining zones by the area (connected component) of the vans.
    seen: set[str] = set()
    for van in problem.vans:
        area = [z for z in remaining if z not in seen and problem.reachable(van.node, z)]
        if not area:
            continue
        seen.update(area)
        on_board = sum(
            load for _, node, load in stuck if problem.reachable(van.node, node)
        )
        surplus = sum(remaining[z] for z in area if remaining[z] > 0) + on_board
        deficit = -sum(remaining[z] for z in area if remaining[z] < 0)
        # How many scooters on each side cannot be matched in this area.
        excess = {1: max(0, surplus - deficit - on_board), -1: max(0, deficit - surplus)}
        for zone in area:
            sign = 1 if remaining[zone] > 0 else -1
            amount = abs(remaining[zone])
            unmatched = min(amount, excess[sign])
            excess[sign] -= unmatched
            if unmatched:
                result.append(Unserved(zone, sign * unmatched, "no_counterpart"))
            if amount > unmatched:
                result.append(Unserved(zone, sign * (amount - unmatched), "limits"))

    result.extend(
        Unserved(zone, amount, "unreachable")
        for zone, amount in remaining.items()
        if zone not in seen
    )
    for zone, amount in left_low.items():
        if amount > 0:
            reached = any(problem.reachable(van.node, zone) for van in problem.vans)
            reason = "limits" if reached else "unreachable"
            result.append(Unserved(zone, amount, reason, low_battery=True))
    return result
