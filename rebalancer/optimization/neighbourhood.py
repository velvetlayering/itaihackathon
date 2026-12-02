"""Neighbour moves shared by Simulated Annealing and Tabu Search.

A move takes a feasible solution and returns (new solution, touched job ids),
or None when the random attempt was not possible. Infeasible neighbours are
rejected straight away, so the search always stays inside the constraints.
"""

from __future__ import annotations

from dataclasses import replace
from random import Random
from typing import Callable

from rebalancer.planning.greedy import best_insertion
from rebalancer.planning.problem import PlanningProblem
from rebalancer.planning.solution import Job, Route, Solution, replace_routes

Move = tuple[Solution, frozenset[int]]


def _without(route: Route, job_id: int) -> Route:
    return tuple(token for token in route if token != job_id and token != -job_id)


def _van_of(solution: Solution, job_id: int) -> int | None:
    for index, route in enumerate(solution.routes):
        if -job_id in route:
            return index
    return None


def _pick_assigned(solution: Solution, rng: Random) -> int | None:
    assigned = sorted(solution.jobs.keys() - solution.unassigned)
    return rng.choice(assigned) if assigned else None


def _insert_randomly(route: Route, job: Job, rng: Random) -> Route:
    i = rng.randint(0, len(route))
    if job.on_board:
        return route[:i] + (-job.id,) + route[i:]
    j = rng.randint(i, len(route))
    return route[:i] + (job.id,) + route[i:j] + (-job.id,) + route[j:]


def move_job(problem: PlanningProblem, solution: Solution, rng: Random) -> Move | None:
    """Take one job out and put it at random positions of any van."""
    job_id = _pick_assigned(solution, rng)
    if job_id is None:
        return None
    job = solution.jobs[job_id]
    old = _van_of(solution, job_id)
    new = job.van if job.on_board else rng.randrange(len(problem.vans))
    changes = {old: _without(solution.routes[old], job_id)}
    changes[new] = _insert_randomly(changes.get(new, solution.routes[new]), job, rng)
    result = replace_routes(problem, solution, changes)
    return (result, frozenset({job_id})) if result else None


def move_token(problem: PlanningProblem, solution: Solution, rng: Random) -> Move | None:
    """Shift one pickup or drop-off inside its route."""
    index = rng.randrange(len(problem.vans))
    route = solution.routes[index]
    if len(route) < 2:
        return None
    i, j = rng.sample(range(len(route)), 2)
    token = route[i]
    rest = route[:i] + route[i + 1 :]
    result = replace_routes(problem, solution, {index: rest[:j] + (token,) + rest[j:]})
    return (result, frozenset({abs(token)})) if result else None


def move_block(problem: PlanningProblem, solution: Solution, rng: Random) -> Move | None:
    """Shift a block of tokens inside a route and sometimes reverse it.

    The reversed version is the 2-opt idea from tutorial 6. Whole stops move
    together, which single-token moves cannot do without a detour in between.
    """
    index = rng.randrange(len(problem.vans))
    route = solution.routes[index]
    if len(route) < 3:
        return None
    i, j = sorted(rng.sample(range(len(route) + 1), 2))
    block, rest = route[i:j], route[:i] + route[j:]
    if rng.random() < 0.5:
        block = block[::-1]
    k = rng.randint(0, len(rest))
    result = replace_routes(problem, solution, {index: rest[:k] + block + rest[k:]})
    return (result, frozenset(abs(token) for token in block)) if result else None


def swap_targets(problem: PlanningProblem, solution: Solution, rng: Random) -> Move | None:
    """Exchange the drop-off zones of two jobs.

    If the quantities differ, the larger job keeps the rest as a new job with
    its old target, so the totals per zone stay the same.
    """
    if len(solution.jobs) < 2:
        return None
    a_id, b_id = rng.sample(sorted(solution.jobs), 2)
    if solution.jobs[a_id].qty < solution.jobs[b_id].qty:
        a_id, b_id = b_id, a_id
    a, b = solution.jobs[a_id], solution.jobs[b_id]
    if a.target == b.target:
        return None
    jobs = dict(solution.jobs)
    jobs[a_id] = replace(a, target=b.target, qty=b.qty)
    jobs[b_id] = replace(b, target=a.target)
    rest_id = None
    if a.qty > b.qty:
        rest_id = max(jobs) + 1
        jobs[rest_id] = Job(rest_id, a.source, a.target, a.qty - b.qty, a.van)

    # The drop-off tokens also trade places, so every zone keeps its position
    # in the visiting order. The rest job stays with the old drop-off of `a`.
    van_a, van_b = _van_of(solution, a_id), _van_of(solution, b_id)
    changes: dict[int, Route] = {}
    for index in {van_a, van_b} - {None}:
        tokens: list[int] = []
        for token in solution.routes[index]:
            if van_a == van_b and token in (-a_id, -b_id):
                tokens.append(-b_id if token == -a_id else -a_id)
                if rest_id and token == -a_id:
                    tokens.append(-rest_id)
            else:
                tokens.append(token)
                if rest_id and token == -a_id:
                    tokens.append(-rest_id)
            if rest_id and token == a_id:
                tokens.append(rest_id)
        changes[index] = tuple(tokens)
    result = replace_routes(problem, solution, changes, jobs)
    return (result, frozenset({a_id, b_id})) if result else None


def exchange_jobs(
    problem: PlanningProblem, solution: Solution, rng: Random
) -> Move | None:
    """Swap whole jobs between vans, leaving their quantities unchanged."""
    assigned = sorted(
        job_id for job_id in solution.jobs.keys() - solution.unassigned
        if not solution.jobs[job_id].on_board
    )
    if len(assigned) < 2:
        return None
    first = rng.choice(assigned)
    first_van = _van_of(solution, first)
    others = [job_id for job_id in assigned if _van_of(solution, job_id) != first_van]
    if not others:
        return None
    second = rng.choice(others)
    second_van = _van_of(solution, second)
    changes = {}
    for index, old, new in ((first_van, first, second), (second_van, second, first)):
        changes[index] = tuple(
            new if token == old else -new if token == -old else token
            for token in solution.routes[index]
        )
    result = replace_routes(problem, solution, changes)
    return (result, frozenset({first, second})) if result else None


def split_job(problem: PlanningProblem, solution: Solution, rng: Random) -> Move | None:
    """Cut a job in two and give the new part to any van (split visits)."""
    job_id = _pick_assigned(solution, rng)
    if job_id is None or solution.jobs[job_id].qty < 2:
        return None
    job = solution.jobs[job_id]
    part = rng.randint(1, job.qty - 1)
    new_id = max(solution.jobs) + 1
    jobs = dict(solution.jobs)
    jobs[job_id] = replace(job, qty=job.qty - part)
    jobs[new_id] = replace(job, id=new_id, qty=part)
    old = _van_of(solution, job_id)
    new = job.van if job.on_board else rng.randrange(len(problem.vans))
    changes = {old: solution.routes[old]}
    changes[new] = _insert_randomly(changes.get(new, solution.routes[new]), jobs[new_id], rng)
    result = replace_routes(problem, solution, changes, jobs)
    return (result, frozenset({job_id, new_id})) if result else None


def merge_jobs(problem: PlanningProblem, solution: Solution, rng: Random) -> Move | None:
    """Join two jobs with the same source and target. This undoes splits."""
    groups: dict[tuple, list[int]] = {}
    for job_id in sorted(solution.jobs.keys() - solution.unassigned):
        job = solution.jobs[job_id]
        groups.setdefault((job.source, job.target, job.van), []).append(job_id)
    candidates = [ids for ids in groups.values() if len(ids) > 1]
    if not candidates:
        return None
    keep, drop = rng.sample(rng.choice(candidates), 2)
    jobs = dict(solution.jobs)
    jobs[keep] = replace(jobs[keep], qty=jobs[keep].qty + jobs[drop].qty)
    del jobs[drop]
    changes = {_van_of(solution, keep): solution.routes[_van_of(solution, keep)]}
    dropped_from = _van_of(solution, drop)
    changes[dropped_from] = _without(solution.routes[dropped_from], drop)
    result = replace_routes(problem, solution, changes, jobs)
    return (result, frozenset({keep})) if result else None


def rebuild_zone(problem: PlanningProblem, solution: Solution, rng: Random) -> Move | None:
    """Remove jobs of one zone (at most 3) and reinsert them greedily.

    A zone visit disappears only when all its jobs leave together, and
    one-job moves cannot do that without first making the route longer.
    """
    job_id = _pick_assigned(solution, rng)
    if job_id is None:
        return None
    job = solution.jobs[job_id]
    zone = job.target if job.on_board or rng.random() < 0.5 else job.source
    removed = [
        other.id
        for other in solution.jobs.values()
        if zone in (other.source, other.target) and other.id not in solution.unassigned
    ]
    rng.shuffle(removed)
    removed = removed[:3]
    changes = {}
    for index, route in enumerate(solution.routes):
        kept = tuple(token for token in route if abs(token) not in removed)
        if kept != route:
            changes[index] = kept
    current = replace_routes(problem, solution, changes)
    for removed_id in removed:
        if current is None:
            return None
        current = best_insertion(problem, current, removed_id)
    return (current, frozenset(removed)) if current else None


def serve_unassigned(
    problem: PlanningProblem, solution: Solution, rng: Random
) -> Move | None:
    """Try to add a job that did not fit, if needed in place of another job."""
    if not solution.unassigned:
        return None
    job_id = rng.choice(sorted(solution.unassigned))
    result = best_insertion(problem, solution, job_id)
    if result is not None:
        return (result, frozenset({job_id}))
    other = _pick_assigned(solution, rng)
    if other is None:
        return None
    index = _van_of(solution, other)
    current = replace_routes(
        problem, solution, {index: _without(solution.routes[index], other)}
    )
    current = best_insertion(problem, current, job_id) if current else None
    if current is None:
        return None
    return (best_insertion(problem, current, other) or current, frozenset({job_id, other}))


def use_other_zone(
    problem: PlanningProblem, solution: Solution, rng: Random
) -> Move | None:
    """Replace one end of a job with a zone that still has unmatched scooters.

    Only possible when total surplus and total deficit differ, for example
    after closures. Then the search may choose which zones to serve.
    """
    left = dict(problem.imbalance)
    for job in solution.jobs.values():
        if job.source is not None:
            left[job.source] -= job.qty
        left[job.target] += job.qty
    spare = sorted(zone for zone, amount in left.items() if amount != 0)
    job_id = _pick_assigned(solution, rng)
    if not spare or job_id is None:
        return None
    zone, job = rng.choice(spare), solution.jobs[job_id]
    if abs(left[zone]) < job.qty or (left[zone] > 0 and job.on_board):
        return None
    changed = replace(job, source=zone) if left[zone] > 0 else replace(job, target=zone)
    jobs = dict(solution.jobs)
    jobs[job_id] = changed
    index = _van_of(solution, job_id)
    current = replace_routes(
        problem, solution, {index: _without(solution.routes[index], job_id)}, jobs
    )
    current = best_insertion(problem, current, job_id) if current else None
    return (current, frozenset({job_id})) if current else None


# Splits are rare and merges common on purpose. Frequent splits cut the work into
# many tiny jobs, which makes the search both slower and worse.
_MOVES: list[tuple[Callable[..., Move | None], float]] = [
    (move_job, 28),
    (move_token, 18),
    (move_block, 20),
    (swap_targets, 22),
    (split_job, 1),
    (merge_jobs, 10),
    (rebuild_zone, 4),
]
_FUNCTIONS = [function for function, _ in _MOVES]
_WEIGHTS = [weight for _, weight in _MOVES]


def random_neighbour(
    problem: PlanningProblem,
    solution: Solution,
    rng: Random,
    *,
    allow_job_exchange: bool = False,
) -> Move | None:
    if allow_job_exchange and rng.random() < 0.03:
        return exchange_jobs(problem, solution, rng)
    if solution.missing and rng.random() < 0.05:
        return serve_unassigned(problem, solution, rng)
    if rng.random() < 0.02:
        return use_other_zone(problem, solution, rng)
    function = rng.choices(_FUNCTIONS, _WEIGHTS)[0]
    return function(problem, solution, rng)
