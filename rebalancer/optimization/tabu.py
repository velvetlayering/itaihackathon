"""Tabu Search (week 6, tutorial 6).

Every iteration samples a candidate list and takes the best allowed candidate,
even when it is worse than the current solution. The jobs it touched become
tabu: they must not be changed again for `tenure` iterations, so the search
cannot simply undo its last steps.

Aspiration: a tabu move is allowed when it gives a new best solution.

Two details matter a lot in this problem:
- Equal-cost moves are allowed. Pairing zones in a different way often costs
  nothing at first, yet it is the only road to a better plan (a plateau).
- After many iterations without a new best, the search restarts from the best
  solution after 12 random moves (a kick), so it can reach distant regions.
"""

from __future__ import annotations

from dataclasses import dataclass
from random import Random

from rebalancer.optimization.neighbourhood import random_neighbour
from rebalancer.planning.problem import PlanningProblem
from rebalancer.planning.solution import Solution


@dataclass(frozen=True)
class TabuParams:
    iterations: int = 1_500
    candidates: int = 60
    tenure: int = 3
    restart_after: int = 100  # iterations without a new best
    kick_moves: int = 12  # random moves made after each restart


def tabu_search(
    problem: PlanningProblem,
    initial: Solution,
    seed: int = 0,
    params: TabuParams = TabuParams(),
) -> Solution:
    rng = Random(seed)
    current = best = initial
    tabu_until: dict[int, int] = {}  # job id -> first iteration when it is free
    last_improvement = 0

    for iteration in range(params.iterations):
        chosen = None
        for _ in range(params.candidates):
            move = random_neighbour(problem, current, rng)
            if move is None:
                continue
            candidate, touched = move
            if candidate.routes == current.routes and candidate.jobs == current.jobs:
                continue  # nothing changed
            is_tabu = any(tabu_until.get(job_id, 0) > iteration for job_id in touched)
            if is_tabu and not candidate.key < best.key:
                continue
            if chosen is None or candidate.key < chosen[0].key:
                chosen = move

        if chosen is not None:
            current, touched = chosen
            for job_id in touched:
                tabu_until[job_id] = iteration + 1 + params.tenure
            if current.key < best.key:
                best, last_improvement = current, iteration

        if iteration - last_improvement >= params.restart_after:
            current, last_improvement = best, iteration
            tabu_until.clear()
            for _ in range(params.kick_moves):
                move = random_neighbour(problem, current, rng)
                if move is not None and move[0].missing <= best.missing:
                    current = move[0]
    return best
