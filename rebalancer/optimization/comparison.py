"""Compare SA and Tabu with the same starting plan and wall-clock budget."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from math import isfinite
from pathlib import Path
from time import perf_counter

from rebalancer.benchmarks import official
from rebalancer.benchmarks.runner import RunTotals, _check_replay
from rebalancer.planning.validator import validate_plan
from rebalancer.simulation.engine import Simulation
from rebalancer.core.models import Scenario
from rebalancer.optimization.annealing import AnnealingParams, simulated_annealing
from rebalancer.optimization.tabu import TabuParams, tabu_search
from rebalancer.planning.greedy import greedy
from rebalancer.planning.problem import problem_from_scenario
from rebalancer.planning.solution import build_plan


@dataclass(frozen=True)
class TimedResult:
    algorithm: str
    seed: int
    budget_s: float
    runtime_s: float
    initial_missing: int
    initial_km: float
    km: float
    makespan_min: float
    missing: int
    complete: bool


def checked_totals(scenario: Scenario, problem, plan) -> RunTotals:
    """Validate the plan and replay its actual roads with benchmark v2."""
    if errors := validate_plan(problem, plan):
        raise RuntimeError(f'Invalid plan: {errors[:3]}')
    simulation = Simulation(scenario, plan, 'greedy', 0)
    simulation.run_to_end()
    if scenario.official_case is not None:
        result = official.evaluate(scenario, official.solution_from_simulation(simulation))
        _check_replay(simulation, result)
        return RunTotals(result['complete'], result['unmet_target'], result['distance_km'],
                         result['makespan_minutes'], len(simulation.reroutes))
    missing = sum(max(0, target - simulation.inventory.get(zone, 0))
                  for zone, target in scenario.target.items())
    return RunTotals(missing == 0, missing, sum(v.km for v in simulation.vans),
                     max((v.finish_min for v in simulation.vans), default=0.0),
                     len(simulation.reroutes))


def compare_algorithms(
    scenario: Scenario, seconds: float = 1.0, seeds: tuple[int, ...] = (1, 2, 3, 4, 5),
    *, job_exchange: bool = False,
) -> list[TimedResult]:
    """Exclude initial Greedy construction and validation from the search budget.

    Each search gets its own timer. Order alternates between seeds to reduce
    order effects. A time limit is checked between moves, not during a move.
    """
    if not isfinite(seconds) or seconds <= 0 or not seeds:
        raise ValueError('Use a positive finite budget and at least one seed')
    problem = problem_from_scenario(scenario)
    initial = greedy(problem)
    baseline = checked_totals(scenario, problem, build_plan(problem, initial))
    results = []
    for index, seed in enumerate(seeds):
        for algorithm in (('sa', 'tabu') if index % 2 == 0 else ('tabu', 'sa')):
            started = perf_counter()
            if algorithm == 'sa':
                params = AnnealingParams(iterations=1_000_000_000,
                    job_exchange=job_exchange, time_limit_s=seconds)
                solution = simulated_annealing(problem, initial, seed, params)
            else:
                params = TabuParams(iterations=1_000_000_000,
                    job_exchange=job_exchange, time_limit_s=seconds)
                solution = tabu_search(problem, initial, seed, params)
            elapsed = perf_counter() - started
            totals = checked_totals(scenario, problem, build_plan(problem, solution))
            results.append(TimedResult(algorithm, seed, seconds, elapsed,
                baseline.missing, baseline.km, totals.km, totals.makespan_min,
                totals.missing, totals.complete))
    return results


def main() -> None:
    from rebalancer.benchmarks.scenario_io import load_case, load_scenario
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scenario', help='Shared case id or a scenario JSON path')
    parser.add_argument('--seconds', type=float, default=1.0)
    parser.add_argument('--seeds', type=int, nargs='+', default=[1, 2, 3, 4, 5])
    parser.add_argument('--job-exchange', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    scenario = load_scenario(args.scenario) if Path(args.scenario).is_file() else load_case(args.scenario)
    rows = compare_algorithms(scenario, args.seconds, tuple(args.seeds),
        job_exchange=args.job_exchange)
    text = json.dumps([asdict(row) for row in rows], indent=2)
    if args.output:
        args.output.write_text(text + '\n', encoding='utf-8')
    print(text)


if __name__ == '__main__':
    main()
