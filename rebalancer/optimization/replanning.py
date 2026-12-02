"""Dynamic replanning after a road closure.

Stage 1, `detour`: keep every stop in the same order and let A* find new paths.
        It takes a few milliseconds, so the vans get instructions at once. If a stop
        became unreachable or too late, only the affected jobs are taken out
        and inserted again where they still fit.
Stage 2, `reoptimise`: a short optimiser run over ALL vans, starting from their
        real positions and loads. Work may move between vans. The new plan is
        used only when it is strictly better than the stage 1 plan.
"""

from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

from rebalancer.core.models import Plan, Stop
from rebalancer.optimization.annealing import AnnealingParams
from rebalancer.optimization.solver import improve
from rebalancer.optimization.tabu import TabuParams
from rebalancer.planning.greedy import greedy, insert_all, pair_zones
from rebalancer.planning.problem import PlanningProblem
from rebalancer.planning.solution import (
    Job,
    Route,
    Solution,
    build_plan,
    evaluate_route,
    make_solution,
    route_stops,
)

REPLAN_EFFORT = 0.3  # share of the full iteration budget


@dataclass
class ReplanResult:
    plan: Plan
    accepted: bool  # stage 2 only: is the new plan better than the detour?
    detour_km: float
    detour_makespan_min: float
    detour_missing: int
    new_km: float
    new_makespan_min: float
    new_missing: int
    runtime_s: float


def encode_stops(
    problem: PlanningProblem, stops_per_van: list[list[Stop]]
) -> tuple[dict[int, Job], tuple[Route, ...]]:
    """Turn planned stops back into jobs and tokens.

    Scooters are matched first in, first out: the ones on board first, then
    the pickups in route order. The stop order does not change.
    """
    jobs: dict[int, Job] = {}
    routes: list[Route] = []
    next_id = 1
    for index, (van, stops) in enumerate(zip(problem.vans, stops_per_van)):
        # Each lot: [source or None, scooters left, stop index of the pickup]
        lots: list[list] = [[None, van.load, -1]] if van.load else []
        tokens_at: list[list[int]] = [[] for _ in stops]
        for position, stop in enumerate(stops):
            if stop.delta > 0:
                lots.append([stop.zone, stop.delta, position])
                continue
            need = -stop.delta
            while need and lots:
                lot = lots[0]
                qty = min(need, lot[1])
                source, pickup_position = lot[0], lot[2]
                jobs[next_id] = Job(
                    next_id, source, stop.zone, qty, index if source is None else None
                )
                if source is not None:
                    tokens_at[pickup_position].append(next_id)
                tokens_at[position].append(-next_id)
                next_id += 1
                need -= qty
                lot[1] -= qty
                if lot[1] == 0:
                    lots.pop(0)
        routes.append(tuple(token for tokens in tokens_at for token in tokens))
    return jobs, tuple(routes)


def _drop_infeasible_jobs(
    problem: PlanningProblem, jobs: dict[int, Job], routes: tuple[Route, ...]
) -> tuple[Route, ...]:
    """Remove jobs from broken routes until each route is feasible."""
    fixed = []
    for index, van in enumerate(problem.vans):
        route = tuple(
            token
            for token in routes[index]
            if problem.reachable(van.node, jobs[abs(token)].target)
            and (
                jobs[abs(token)].source is None
                or problem.reachable(van.node, jobs[abs(token)].source)
            )
        )
        while route and evaluate_route(problem, jobs, index, route) is None:
            last = abs(route[-1])  # the latest drop-off is the first to be late
            route = tuple(token for token in route if abs(token) != last)
        fixed.append(route)
    return tuple(fixed)


def _repair(
    problem: PlanningProblem, stops_per_van: list[list[Stop]], add_work: bool = False
) -> Solution:
    """Closest feasible version of the current plan.

    While the old stops are still feasible, they stay exactly the same. Extra
    work is added only when something had to be removed, or with `add_work`.
    """
    jobs, old_routes = encode_stops(problem, stops_per_van)
    routes = _drop_infeasible_jobs(problem, jobs, old_routes)
    assigned = {abs(token) for route in routes for token in route}
    kept = {job_id: job for job_id, job in jobs.items() if job_id in assigned}

    # Pair everything that is not assigned again, using only reachable zones.
    left = dict(problem.imbalance)
    loads = [van.load for van in problem.vans]
    for job in kept.values():
        if job.source is None:
            loads[job.van] -= job.qty
        else:
            left[job.source] -= job.qty
        left[job.target] += job.qty
    kept |= pair_zones(problem, left, loads, first_id=max(jobs, default=0) + 1)

    solution = make_solution(problem, kept, routes)
    if solution is None:
        raise RuntimeError("A repaired plan must be feasible")
    if add_work or routes != old_routes:
        solution = insert_all(problem, solution)
    return solution


def detour(
    problem: PlanningProblem, stops_per_van: list[list[Stop]]
) -> tuple[Plan, bool]:
    """Stage 1. Return the plan and whether the stops had to change."""
    started = perf_counter()
    solution = _repair(problem, stops_per_van)
    plan = build_plan(problem, solution, "detour", perf_counter() - started)
    old = [[stop for stop in stops] for stops in stops_per_van]
    new = [route_stops(solution.jobs, route) for route in solution.routes]
    return plan, old != new


def reoptimise(
    problem: PlanningProblem,
    stops_per_van: list[list[Stop]],
    algorithm: str = "sa",
    seed: int = 0,
    effort: float = REPLAN_EFFORT,
    *,
    annealing_params: AnnealingParams | None = None,
    tabu_params: TabuParams | None = None,
    sa_workers: int = 1,
) -> ReplanResult:
    """Stage 2. `stops_per_van` is the stage 1 plan that must be beaten."""
    started = perf_counter()
    baseline = _repair(problem, stops_per_van)
    starts = [baseline, _repair(problem, stops_per_van, add_work=True), greedy(problem)]
    best = min(starts, key=lambda solution: solution.key)
    best = improve(problem, best, algorithm, seed, effort,
                   annealing_params=annealing_params, tabu_params=tabu_params,
                   sa_workers=sa_workers)
    accepted = best.key < baseline.key
    chosen = best if accepted else baseline
    runtime = perf_counter() - started
    return ReplanResult(
        plan=build_plan(problem, chosen, algorithm if accepted else "detour", runtime),
        accepted=accepted,
        detour_km=baseline.km,
        detour_makespan_min=baseline.makespan,
        detour_missing=baseline.missing,
        new_km=best.km,
        new_makespan_min=best.makespan,
        new_missing=best.missing,
        runtime_s=runtime,
    )
