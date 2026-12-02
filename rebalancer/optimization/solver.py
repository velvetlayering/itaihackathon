"""One entry point for all planning algorithms."""

from __future__ import annotations

from dataclasses import replace
from time import perf_counter

from rebalancer.core.models import Plan
from rebalancer.optimization.annealing import AnnealingParams, simulated_annealing
from rebalancer.optimization.parallel import parallel_annealing
from rebalancer.optimization.tabu import TabuParams, tabu_search
from rebalancer.planning.greedy import greedy
from rebalancer.planning.problem import PlanningProblem
from rebalancer.planning.solution import Solution, build_plan

ALGORITHMS = {
    "greedy": "Greedy",
    "sa": "Simulated Annealing",
    "tabu": "Tabu Search",
}


def improve(
    problem: PlanningProblem,
    initial: Solution,
    algorithm: str,
    seed: int = 0,
    effort: float = 1.0,
    *,
    annealing_params: AnnealingParams | None = None,
    tabu_params: TabuParams | None = None,
    sa_workers: int = 1,
) -> Solution:
    """Improve a solution; `effort` scales its iteration budget.

    Fixed-iteration results are repeatable. Optional time limits depend on
    computer speed and load.
    """
    if algorithm not in ALGORITHMS:
        raise ValueError(f"Unknown algorithm '{algorithm}'")
    if sa_workers < 1:
        raise ValueError('At least one SA worker is required')
    if not problem.vans or not initial.jobs:
        return initial  # nothing to optimise
    if algorithm == "sa":
        params = annealing_params or AnnealingParams()
        iterations = max(1, int(params.iterations * effort))
        if sa_workers > 1:
            return parallel_annealing(problem, initial, seed, replace(params, iterations=iterations), sa_workers)
        return simulated_annealing(problem, initial, seed, replace(params, iterations=iterations))
    if algorithm == "tabu":
        tabu_params = tabu_params or TabuParams()
        iterations = max(1, int(tabu_params.iterations * effort))
        return tabu_search(problem, initial, seed, replace(tabu_params, iterations=iterations))
    return initial


def solve(
    problem: PlanningProblem, algorithm: str = "sa", seed: int = 0, effort: float = 1.0,
    *, annealing_params: AnnealingParams | None = None,
    tabu_params: TabuParams | None = None, sa_workers: int = 1,
) -> Plan:
    started = perf_counter()
    solution = improve(problem, greedy(problem), algorithm, seed, effort,
                       annealing_params=annealing_params, tabu_params=tabu_params,
                       sa_workers=sa_workers)
    return build_plan(problem, solution, algorithm, perf_counter() - started)
