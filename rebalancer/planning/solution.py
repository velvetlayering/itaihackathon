"""Solution encoding and scoring.

A solution is a set of jobs. One job means "take `qty` scooters from `source`
to `target`". Each assigned job appears in one van route as two tokens:

    +id  pick up the scooters of job id
    -id  drop off the scooters of job id (always later than the pickup)

Neighbouring tokens at the same zone become ONE stop. This is an indirect
representation (week 10): the genotype is the token list and the phenotype is
the route with stops and quantities. Jobs never change the totals per zone, so
a move only has to be checked for order, capacity, deadline and reachability.

Scooters already on board (during a replan) are jobs without a source. They
have a drop-off token only and must stay in their van.
"""

from __future__ import annotations

from dataclasses import dataclass

from rebalancer.core.models import Plan, RouteLeg, Stop, Unserved, VanRoute
from rebalancer.planning.problem import PlanningProblem

Route = tuple[int, ...]


@dataclass(frozen=True, slots=True)
class Job:
    id: int
    source: str | None
    target: str
    qty: int
    van: int | None = None  # index of the van that already carries the scooters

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

    @property
    def km(self) -> float:
        return sum(km for km, _ in self.stats)

    @property
    def makespan(self) -> float:
        return max((minutes for _, minutes in self.stats), default=0.0)

    @property
    def key(self) -> tuple[int, float, float]:
        """Lexicographic goal: fewest missing, then shortest, then fastest.

        Distance is rounded to one metre, so floating-point noise does not
        hide the tie-break on time.
        """
        return (self.missing, round(self.km, 3), round(self.makespan, 3))


# Weights that turn the lexicographic goal into one number for SA. One missing
# scooter outweighs any detour, and time only breaks near-ties in distance.
MISSING_PENALTY_KM = 1000.0
MAKESPAN_WEIGHT = 1e-4


def energy(solution: Solution) -> float:
    return (
        MISSING_PENALTY_KM * solution.missing
        + solution.km
        + MAKESPAN_WEIGHT * solution.makespan
    )


def evaluate_route(
    problem: PlanningProblem, jobs: dict[int, Job], van_index: int, route: Route
) -> tuple[float, float] | None:
    """Return (km, finish minute), or None when the route breaks a constraint."""
    van = problem.vans[van_index]
    legs = problem.legs
    node, load, minutes, km = van.node, van.load, van.ready_min, 0.0
    if not route:
        return (0.0, minutes)
    if not van.available:
        return None
    stop = None
    picked: set[int] = set()
    for token in route:
        if token > 0:
            job = jobs[token]
            zone = job.source
            load += job.qty
            picked.add(token)
            if zone is None or load > van.capacity:
                return None
        else:
            job = jobs[-token]
            zone = job.target
            load -= job.qty
            if job.source is None:
                if job.van != van_index:
                    return None
            # PB-07: A repeated drop still passes the pickup check and may make load negative.
            elif -token not in picked:
                return None  # drop-off before pickup
        if zone != stop:
            leg = legs.get((node, zone))
            if leg is None:
                return None
            km += leg[0]
            minutes += leg[1] + problem.service_min
            node = stop = zone
    if minutes > problem.horizon_min + 1e-9:
        return None
    return (km, minutes)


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
    assigned = {-token for route in routes for token in route if token < 0}
    delivered = sum(jobs[job_id].qty for job_id in assigned)
    return Solution(
        jobs=jobs,
        routes=routes,
        stats=tuple(stats),
        unassigned=frozenset(jobs.keys() - assigned),
        missing=problem.total_deficit - delivered,
    )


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
    assigned = {-token for route in routes for token in route if token < 0}
    delivered = sum(new_jobs[job_id].qty for job_id in assigned)
    return Solution(
        jobs=new_jobs,
        routes=tuple(routes),
        stats=tuple(stats),
        unassigned=frozenset(new_jobs.keys() - assigned),
        missing=problem.total_deficit - delivered,
    )


# --------------------------------------------------------------------------
# From the encoded solution to a readable plan
# --------------------------------------------------------------------------


def route_stops(jobs: dict[int, Job], route: Route) -> list[Stop]:
    """Merge neighbouring tokens at the same zone into stops."""
    stops: list[Stop] = []
    for token in route:
        job = jobs[abs(token)]
        zone = job.source if token > 0 else job.target
        delta = job.qty if token > 0 else -job.qty
        if stops and stops[-1].zone == zone:
            stops[-1] = Stop(zone, stops[-1].delta + delta)
        else:
            stops.append(Stop(zone, delta))
    return stops


def build_plan(
    problem: PlanningProblem,
    solution: Solution,
    algorithm: str = "",
    runtime_s: float = 0.0,
) -> Plan:
    routes = []
    for van, route in zip(problem.vans, solution.routes):
        node, clock, load, km = van.node, van.ready_min, van.load, 0.0
        legs = []
        for stop in route_stops(solution.jobs, route):
            path = problem.paths.find(node, stop.zone)
            if path is None:
                raise ValueError(f"No open path from {node} to {stop.zone}")
            arrive = clock + path.minutes
            finish = arrive + problem.service_min
            load += stop.delta
            legs.append(RouteLeg(stop, path, clock, arrive, finish, load))
            node, clock, km = stop.zone, finish, km + path.km
        routes.append(VanRoute(van.id, van.node, legs, km, clock))
    return Plan(routes, explain_unserved(problem, routes), algorithm, runtime_s)


def explain_unserved(problem: PlanningProblem, routes: list[VanRoute]) -> list[Unserved]:
    """List what the plan leaves undone and why.

    Reasons:
      unreachable     closures cut the zone off from every van
      no_counterpart  the reachable area has no matching surplus or deficit
      deadline        a match exists, but no feasible way to move it was found
                      before the deadline
      on_board        scooters stay in a van because no drop-off was planned
    """
    left = dict(problem.imbalance)
    stuck: list[tuple[str, str, int]] = []  # van id, van node, scooters
    for van, route in zip(problem.vans, routes):
        load = van.load
        for stop in route.stops:
            left[stop.zone] = left.get(stop.zone, 0) - stop.delta
            load += stop.delta
        if load:
            stuck.append((van.id, van.node, load))

    result = [Unserved(van_id, load, "on_board") for van_id, _, load in stuck]
    remaining = {zone: amount for zone, amount in left.items() if amount != 0}

    # Group the remaining zones by the area (connected component) of the vans.
    seen: set[str] = set()
    for van in problem.vans:
        # PB-05: Reachability from one van does not imply a path between these stations.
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
                result.append(Unserved(zone, sign * (amount - unmatched), "deadline"))

    result.extend(
        Unserved(zone, amount, "unreachable")
        for zone, amount in remaining.items()
        if zone not in seen
    )
    return result
