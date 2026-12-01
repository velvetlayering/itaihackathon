"""Greedy construction: the baseline and the starting point for SA and Tabu.

Step 1, nearest pairing. Repeatedly join the closest surplus and deficit zones
        into a job of at most one van load.
Step 2, cheapest insertion. Take the jobs one by one and put each where it adds
        the least distance, over all vans and all pairs of positions.

Each choice is locally optimal and never revised, which is why the result is
fast to get but usually not the shortest.
"""

from __future__ import annotations

from rebalancer.planning.problem import PlanningProblem
from rebalancer.planning.solution import (
    Job,
    Solution,
    evaluate_route,
    make_solution,
    replace_routes,
)


def pair_zones(
    problem: PlanningProblem,
    imbalance: dict[str, int] | None = None,
    loads: list[int] | None = None,
    first_id: int = 1,
) -> dict[int, Job]:
    """Step 1. `imbalance` and `loads` default to the whole problem."""
    left = dict(problem.imbalance if imbalance is None else imbalance)
    loads = [van.load for van in problem.vans] if loads is None else loads
    jobs: dict[int, Job] = {}

    def add(source: str | None, target: str, qty: int, van: int | None = None) -> None:
        job_id = first_id + len(jobs)
        jobs[job_id] = Job(job_id, source, target, qty, van)

    # Scooters on board go first: they are tied to their van.
    for index, van in enumerate(problem.vans):
        load = loads[index]
        targets = [z for z, d in left.items() if d < 0 and problem.reachable(van.node, z)]
        for zone in sorted(targets, key=lambda z: (problem.legs[van.node, z][0], z)):
            qty = min(load, -left[zone])
            if qty > 0:
                add(None, zone, qty, index)
                left[zone] += qty
                load -= qty

    max_qty = min((van.capacity for van in problem.vans), default=0)
    if max_qty <= 0:
        return jobs
    served = {z for z in left if any(problem.reachable(v.node, z) for v in problem.vans)}
    pairs = sorted(
        (problem.legs[source, target][0], source, target)
        for source in served
        if left[source] > 0
        for target in served
        if left[target] < 0 and problem.reachable(source, target)
    )
    for _, source, target in pairs:
        while left[source] > 0 and left[target] < 0:
            qty = min(left[source], -left[target], max_qty)
            add(source, target, qty)
            left[source] -= qty
            left[target] += qty
    return jobs


def best_insertion(
    problem: PlanningProblem, solution: Solution, job_id: int
) -> Solution | None:
    """Put an unassigned job where it adds the least distance (time breaks ties)."""
    job = solution.jobs[job_id]
    best_key, best_van, best_route = None, -1, ()
    van_indexes = [job.van] if job.on_board else range(len(problem.vans))
    for index in van_indexes:
        route = solution.routes[index]
        old_km = solution.stats[index][0]
        for i in range(len(route) + 1):
            if job.on_board:
                candidates = [route[:i] + (-job_id,) + route[i:]]
            else:
                head = route[:i] + (job_id,)
                candidates = [
                    head + route[i:j] + (-job_id,) + route[j:]
                    for j in range(i, len(route) + 1)
                ]
            for candidate in candidates:
                result = evaluate_route(problem, solution.jobs, index, candidate)
                if result is None:
                    continue
                key = (round(result[0] - old_km, 6), result[1])
                if best_key is None or key < best_key:
                    best_key, best_van, best_route = key, index, candidate
    if best_key is None:
        return None
    return replace_routes(problem, solution, {best_van: best_route})


def insert_all(problem: PlanningProblem, solution: Solution) -> Solution:
    """Step 2 for every unassigned job. Jobs that do not fit stay unassigned."""
    queue = sorted(
        solution.unassigned, key=lambda job_id: (not solution.jobs[job_id].on_board, job_id)
    )
    some_van_is_loaded = any(van.load for van in problem.vans)
    while queue:
        job_id = queue.pop(0)
        improved = best_insertion(problem, solution, job_id)
        if improved is not None:
            solution = improved
            continue
        # Undeliverable scooters on board shrink the free space of a van, so a
        # smaller job may still fit.
        job = solution.jobs[job_id]
        if some_van_is_loaded and job.qty > 1:
            jobs = dict(solution.jobs)
            half, new_id = job.qty // 2, max(jobs) + 1
            jobs[job_id] = Job(job_id, job.source, job.target, half, job.van)
            jobs[new_id] = Job(new_id, job.source, job.target, job.qty - half, job.van)
            split = replace_routes(problem, solution, {}, jobs)
            if split is not None:
                solution = split
                queue[:0] = [job_id, new_id]
    return solution


def greedy(problem: PlanningProblem) -> Solution:
    empty = make_solution(problem, pair_zones(problem), tuple(() for _ in problem.vans))
    if empty is None:
        # Empty routes always pass the checks.
        raise RuntimeError("An empty solution must be feasible")
    return insert_all(problem, empty)
