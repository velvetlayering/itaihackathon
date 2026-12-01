"""One entry point for all planning algorithms."""

from __future__ import annotations

from dataclasses import replace
from time import perf_counter

from rebalancer.core.models import Plan
from rebalancer.optimization.annealing import AnnealingParams, simulated_annealing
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
) -> Solution:
    """Improve a solution. `effort` scales the number of iterations, so a
    result depends on the seed and the effort but not on the computer speed."""
    if algorithm not in ALGORITHMS:
        raise ValueError(f"Unknown algorithm '{algorithm}'")
    if not problem.vans or not initial.jobs:
        return initial  # nothing to optimise
    if algorithm == "sa":
        params = AnnealingParams()
        iterations = max(1, int(params.iterations * effort))
        return simulated_annealing(problem, initial, seed, replace(params, iterations=iterations))
    if algorithm == "tabu":
        tabu_params = TabuParams()
        iterations = max(1, int(tabu_params.iterations * effort))
        return tabu_search(problem, initial, seed, replace(tabu_params, iterations=iterations))
    return initial


def solve(
    problem: PlanningProblem, algorithm: str = "sa", seed: int = 0, effort: float = 1.0
) -> Plan:
    started = perf_counter()
    solution = improve(problem, greedy(problem), algorithm, seed, effort)
    return build_plan(problem, solution, algorithm, perf_counter() - started)
