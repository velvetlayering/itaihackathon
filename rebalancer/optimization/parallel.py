"""Independent SA restarts, with the same seeds for any worker count."""

from concurrent.futures import ProcessPoolExecutor
from random import Random
from time import perf_counter

from rebalancer.optimization.annealing import AnnealingParams, _single_run
from rebalancer.planning.problem import PlanningProblem
from rebalancer.planning.solution import Solution


def _restart(arguments: tuple) -> Solution:
    problem, initial, seed, iterations, params, deadline = arguments
    if deadline is not None and perf_counter() >= deadline:
        return initial
    return _single_run(problem, initial, Random(seed), iterations, params, deadline)


def parallel_annealing(
    problem: PlanningProblem, initial: Solution, seed: int = 0,
    params: AnnealingParams = AnnealingParams(), workers: int = 2,
) -> Solution:
    """Share the iteration budget across independent processes.

    `workers=1` executes the identical restart seeds without a process pool.
    Timed runs include startup overhead and are not exactly repeatable.
    """
    if workers < 1:
        raise ValueError('At least one worker is required')
    if not problem.vans or not initial.jobs or params.iterations <= 0 or params.time_limit_s == 0:
        return initial
    runs = max(1, min(params.restarts, params.iterations // params.min_iterations_per_run))
    deadline = None if params.time_limit_s is None else perf_counter() + params.time_limit_s
    rng = Random(seed)
    whole, extra = divmod(params.iterations, runs)
    tasks = [(problem, initial, rng.getrandbits(64), whole + (i < extra), params, deadline)
             for i in range(runs)]
    if workers == 1 or runs == 1:
        results = [_restart(task) for task in tasks]
    else:
        with ProcessPoolExecutor(max_workers=min(workers, runs)) as pool:
            results = list(pool.map(_restart, tasks))
    return min([initial, *results], key=lambda solution: solution.key)


def main() -> None:
    import argparse
    import json
    from dataclasses import asdict
    from pathlib import Path
    from rebalancer.optimization.comparison import checked_totals
    from rebalancer.benchmarks.scenario_io import load_case, load_scenario
    from rebalancer.planning.greedy import greedy
    from rebalancer.planning.problem import problem_from_scenario
    from rebalancer.planning.solution import build_plan

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scenario', help='Shared case id or scenario JSON path')
    parser.add_argument('--workers', type=int, default=2)
    parser.add_argument('--iterations', type=int, default=100_000)
    parser.add_argument('--seed', type=int, default=1)
    parser.add_argument('--job-exchange', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    scenario = load_scenario(args.scenario) if Path(args.scenario).is_file() else load_case(args.scenario)
    problem = problem_from_scenario(scenario)
    params = AnnealingParams(iterations=args.iterations,
        job_exchange=args.job_exchange)
    started = perf_counter()
    solution = parallel_annealing(problem, greedy(problem), args.seed, params, args.workers)
    elapsed = perf_counter() - started
    totals = checked_totals(scenario, problem, build_plan(problem, solution))
    text = json.dumps({'case': scenario.id, 'seed': args.seed, 'workers': args.workers,
                       'runtime_s': elapsed, **asdict(totals)}, indent=2)
    if args.output:
        args.output.write_text(text + '\n', encoding='utf-8')
    print(text)


if __name__ == '__main__':
    main()
