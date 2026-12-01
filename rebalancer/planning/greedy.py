"""Greedy construction: the baseline and the starting point for SA and Tabu.

Step 1, nearest pairing. Repeatedly join the closest surplus and deficit zones
        into a job of at most one van load. Low-battery scooters that must be
        collected become jobs that end at the depot.
Step 2, cheapest insertion. Take the jobs one by one and put each where it adds
        the least distance, over all vans and all pairs of positions.

Each choice is locally optimal and never revised, which is why the result is
fast to get but usually not the shortest.
"""

from __future__ import annotations

from dataclasses import replace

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
    collect: dict[str, int] | None = None,
    low_loads: list[int] | None = None,
    first_id: int = 1,
) -> dict[int, Job]:
    """Step 1. The optional arguments default to the whole problem."""
    left = dict(problem.imbalance if imbalance is None else imbalance)
    collect = problem.collect if collect is None else collect
    low_loads = [van.low for van in problem.vans] if low_loads is None else low_loads
    loads = [van.load for van in problem.vans] if loads is None else loads
    jobs: dict[int, Job] = {}

    def add(
        source: str | None,
        target: str,
        qty: int,
        van: int | None = None,
        is_collect: bool = False,
    ) -> None:
        job_id = first_id + len(jobs)
        jobs[job_id] = Job(job_id, source, target, qty, van, is_collect)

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
        # This job lets the planner visit the depot early to free the van.
        if low_loads[index] and problem.depot is not None:
            add(None, problem.depot, low_loads[index], index, is_collect=True)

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

    for zone, amount in sorted(collect.items()):
        if not any(problem.reachable(van.node, zone) for van in problem.vans):
            continue
        while amount > 0:
            qty = min(amount, max_qty)
            add(zone, problem.depot, qty, is_collect=True)
            amount -= qty
    return jobs


def best_insertion(
    problem: PlanningProblem, solution: Solution, job_id: int
) -> Solution | None:
    """Put an unassigned job where it adds the least distance (time breaks ties).

    The added distance of a pair of positions depends only on the neighbouring
    zones, so it costs O(1). The same holds for a lower bound on the added time
    (driving only, since an insertion never removes a stop). The full check of
    capacity, deadline and order runs only for pairs that can still win.
    """
    job, jobs = solution.jobs[job_id], solution.jobs
    far = float("inf")
    no_leg = (far, far)

    def leg(a: str, b: str | None) -> tuple[float, float]:
        return (0.0, 0.0) if b is None else problem.legs.get((a, b), no_leg)

    best_key, best_van, best_route = None, -1, ()
    van_indexes = [job.van] if job.on_board else range(len(problem.vans))
    for index in van_indexes:
        route = solution.routes[index]
        size = len(route)
        van = problem.vans[index]
        old_km, old_minutes = solution.stats[index]
        time_left = problem.time_limit(van) - old_minutes + 1e-6
        km_left = van.max_km - old_km + 1e-6
        # zones[i] is the zone before position i, zones[i + 1] the one after it.
        zones: list[str | None] = [problem.vans[index].node]
        zones += [jobs[t].source if t > 0 else jobs[-t].target for t in route]
        zones.append(problem.depot)  # the return, or None without a depot

        def added_by(first: str, last: str, i: int) -> tuple[float, float]:
            """Extra (km, minutes) of driving to visit first, then last, at i."""
            before, after = zones[i], zones[i + 1]
            parts = (leg(before, first), leg(first, last), leg(last, after))
            old = leg(before, after)
            return (
                parts[0][0] + parts[1][0] + parts[2][0] - old[0],
                parts[0][1] + parts[1][1] + parts[2][1] - old[1],
            )

        drop = [added_by(job.target, job.target, j) for j in range(size + 1)]
        cheapest_drop = [far] * (size + 2)  # minimum over positions j and later
        for j in range(size, -1, -1):
            cheapest_drop[j] = min(cheapest_drop[j + 1], drop[j][0])
        pairs: list[tuple[float, float, int, int]] = []
        if job.on_board:
            pairs = [(km, minutes, j, j) for j, (km, minutes) in enumerate(drop)]
        else:
            for i in range(size + 1):
                pairs.append((*added_by(job.source, job.target, i), i, i))
                pick_km, pick_minutes = added_by(job.source, job.source, i)
                # Even the cheapest later drop-off cannot beat the best one so far.
                if best_key is not None and pick_km + cheapest_drop[i + 1] > best_key[0] + 1e-5:
                    continue
                pairs.extend(
                    (pick_km + drop[j][0], pick_minutes + drop[j][1], i, j)
                    for j in range(i + 1, size + 1)
                )

        for added, minutes, i, j in pairs:
            if minutes > time_left or added > km_left or added == far:
                continue
            added = round(added, 6)
            if best_key is not None and added > best_key[0]:
                continue
            pickup = () if job.on_board else (job_id,)
            candidate = route[:i] + pickup + route[i:j] + (-job_id,) + route[j:]
            result = evaluate_route(problem, jobs, index, candidate)
            if result is None:
                continue
            key = (added, result[1])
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
    # A smaller job can fit where a larger one cannot, if scooters on board take
    # up space or if the service time depends on the number of scooters.
    size_matters = problem.service_per_scooter_min > 0 or any(
        van.load or van.low for van in problem.vans
    )
    while queue:
        job_id = queue.pop(0)
        job = solution.jobs[job_id]
        improved = best_insertion(problem, solution, job_id)
        if improved is not None:
            # With the benchmark weights, a long trip can cost more than it saves.
            if job.on_board or improved.key < solution.key:
                solution = improved
        elif size_matters and job.qty > 1:
            # Split only when at least one scooter fits. Useless splits would
            # leave many tiny jobs behind and slow down SA and Tabu.
            one = _with_split(problem, solution, job_id, 1)
            if one is not None and best_insertion(problem, one[0], job_id) is not None:
                split = _with_split(problem, solution, job_id, (job.qty + 1) // 2)
                if split is not None:
                    solution, new_id = split
                    queue[:0] = [job_id, new_id]
    return solution


def _with_split(
    problem: PlanningProblem, solution: Solution, job_id: int, qty: int
) -> tuple[Solution, int] | None:
    """Cut an unassigned job: it keeps `qty`, a new job gets the rest."""
    job, jobs = solution.jobs[job_id], dict(solution.jobs)
    new_id = max(jobs) + 1
    jobs[job_id] = replace(job, qty=qty)
    jobs[new_id] = replace(job, id=new_id, qty=job.qty - qty)
    result = replace_routes(problem, solution, {}, jobs)
    return None if result is None else (result, new_id)


def greedy(problem: PlanningProblem) -> Solution:
    empty = make_solution(problem, pair_zones(problem), tuple(() for _ in problem.vans))
    if empty is None:
        # Empty routes always pass the checks.
        raise RuntimeError("An empty solution must be feasible")
    return insert_all(problem, empty)
