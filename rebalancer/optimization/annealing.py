"""Simulated Annealing (week 6, tutorial 6).

A better neighbour is always accepted. A worse one is accepted with
probability exp(-delta / T). T falls geometrically, so the search explores
at first and exploits later. T is in kilometres, like the energy: at T = 2.5 a
plan that is 2.5 km longer is accepted with probability 1/e, about 37%.

Random restarts (week 5): the iteration budget is shared between several
independent runs from the same start, and the best result wins. This lowers the
chance that the whole search ends in one bad local optimum.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import exp, isfinite
from random import Random
from time import perf_counter

from rebalancer.optimization.neighbourhood import random_neighbour
from rebalancer.planning.problem import PlanningProblem
from rebalancer.planning.solution import Solution, energy


@dataclass(frozen=True)
class AnnealingParams:
    iterations: int = 100_000  # total for all restarts
    restarts: int = 4
    min_iterations_per_run: int = 15_000  # small budgets use fewer restarts
    start_temperature: float = 2.5
    end_temperature: float = 0.03
    job_exchange: bool = False
    time_limit_s: float | None = None

    def __post_init__(self) -> None:
        if self.time_limit_s is not None and (not isfinite(self.time_limit_s) or self.time_limit_s < 0):
            raise ValueError('Time limit must be finite and nonnegative')


def simulated_annealing(
    problem: PlanningProblem,
    initial: Solution,
    seed: int = 0,
    params: AnnealingParams = AnnealingParams(),
) -> Solution:
    rng = Random(seed)
    deadline = None if params.time_limit_s is None else perf_counter() + params.time_limit_s
    runs = max(1, min(params.restarts, params.iterations // params.min_iterations_per_run))
    best = initial
    for index in range(runs):
        run_deadline = None
        if deadline is not None:
            now = perf_counter()
            if now >= deadline:
                break
            run_deadline = now + (deadline - now) / (runs - index)
        result = _single_run(problem, initial, rng, params.iterations // runs, params, run_deadline)
        if result.key < best.key:
            best = result
    return best


def _single_run(
    problem: PlanningProblem,
    initial: Solution,
    rng: Random,
    iterations: int,
    params: AnnealingParams,
    deadline: float | None = None,
) -> Solution:
    current, current_energy = initial, energy(initial)
    best = initial
    started = perf_counter() if deadline is not None else None
    temperature = params.start_temperature
    start_temperature = temperature
    cooling = (params.end_temperature / start_temperature) ** (1 / max(1, iterations))

    for _ in range(iterations):
        if deadline is not None:
            now = perf_counter()
            if now >= deadline:
                break
            progress = min(1.0, (now - started) / max(1e-12, deadline - started))
            temperature = start_temperature * (params.end_temperature / start_temperature) ** progress
        move = random_neighbour(problem, current, rng, allow_job_exchange=params.job_exchange)
        if move is not None:
            candidate = move[0]
            candidate_energy = energy(candidate)
            delta = candidate_energy - current_energy
            if delta <= 0 or rng.random() < exp(-delta / temperature):
                current, current_energy = candidate, candidate_energy
                if current.key < best.key:
                    best = current
        temperature *= cooling
    return best
