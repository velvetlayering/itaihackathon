"""Optional optimisation modes keep plans valid and expose comparable results."""


import pytest
from helpers import make_scenario, random_scenario

from rebalancer.optimization import annealing, tabu
from rebalancer.planning.greedy import greedy
from rebalancer.planning.problem import problem_from_scenario
from rebalancer.planning.solution import build_plan
from rebalancer.planning.validator import validate_plan


@pytest.mark.parametrize('method', ['sa', 'tabu'])
def test_zero_time_budget_returns_the_initial_plan(method):
    problem = problem_from_scenario(random_scenario(2))
    initial = greedy(problem)
    if method == 'sa':
        result = annealing.simulated_annealing(problem, initial, 4,
                    annealing.AnnealingParams(time_limit_s=0))
    else:
        result = tabu.tabu_search(problem, initial, 4, tabu.TabuParams(time_limit_s=0))
    assert result == initial


def test_annealing_is_repeatable_and_keeps_a_valid_plan():
    problem = problem_from_scenario(random_scenario(4))
    initial = greedy(problem)
    params = annealing.AnnealingParams(iterations=2000, restarts=2,
                min_iterations_per_run=500)
    first = annealing.simulated_annealing(problem, initial, 2, params)
    second = annealing.simulated_annealing(problem, initial, 2, params)
    assert first == second
    assert first.key <= initial.key
    assert validate_plan(problem, build_plan(problem, first)) == []


def test_parallel_restarts_match_the_same_restarts_run_serially():
    from rebalancer.optimization.parallel import parallel_annealing
    problem = problem_from_scenario(random_scenario(3))
    initial = greedy(problem)
    params = annealing.AnnealingParams(iterations=1200, restarts=4,
                min_iterations_per_run=250)
    serial = parallel_annealing(problem, initial, 19, params, workers=1)
    parallel = parallel_annealing(problem, initial, 19, params, workers=2)
    assert parallel == serial
    assert parallel.key <= initial.key
    assert validate_plan(problem, build_plan(problem, parallel)) == []


def test_solver_accepts_optional_annealing_settings():
    from rebalancer.optimization.solver import solve
    problem = problem_from_scenario(random_scenario(1))
    params = annealing.AnnealingParams(iterations=500)
    plan = solve(problem, 'sa', 1, annealing_params=params)
    assert validate_plan(problem, plan) == []
    assert plan.total_km <= greedy(problem).km + 1e-6


def test_equal_time_comparison_checks_both_algorithms_with_official_rules():
    from rebalancer.optimization.comparison import compare_algorithms
    from rebalancer.benchmarks.scenario_io import load_case
    rows = compare_algorithms(load_case('easy_night_s11'), seconds=0.02, seeds=(3,))
    assert {(r.algorithm, r.seed) for r in rows} == {('sa', 3), ('tabu', 3)}
    assert all(r.budget_s == 0.02 and r.runtime_s >= 0 for r in rows)
    assert all(r.missing >= 0 and r.km >= 0 for r in rows)


def test_comparison_rejects_an_empty_time_budget():
    from rebalancer.optimization.comparison import compare_algorithms
    with pytest.raises(ValueError):
        compare_algorithms(make_scenario({}), seconds=0)


def test_replanning_accepts_optional_optimiser_settings():
    from rebalancer.benchmarks.scenario_io import load_case
    from rebalancer.optimization.replanning import reoptimise
    problem = problem_from_scenario(load_case('easy_night_s11'))
    initial = build_plan(problem, greedy(problem))
    params = annealing.AnnealingParams(iterations=2000, restarts=2,
                min_iterations_per_run=500, job_exchange=True)
    result = reoptimise(problem, [r.stops for r in initial.routes], 'sa', 4,
                        annealing_params=params, sa_workers=2)
    assert validate_plan(problem, result.plan) == []
    assert result.new_missing <= result.detour_missing


@pytest.mark.parametrize('workers', [0, -1])
def test_solver_rejects_nonpositive_worker_counts(workers):
    from rebalancer.optimization.solver import solve
    problem = problem_from_scenario(random_scenario(1))
    with pytest.raises(ValueError):
        solve(problem, 'sa', sa_workers=workers)
