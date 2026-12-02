"""Whole-job exchange preserves work and respects van constraints."""
from dataclasses import replace
from random import Random
import pytest
from helpers import make_scenario, random_scenario
from rebalancer.optimization import neighbourhood
from rebalancer.planning.problem import problem_from_scenario
from rebalancer.planning.solution import Job, make_solution, build_plan
from rebalancer.planning.validator import validate_plan

def fixture():
    city = random_scenario(1).city
    a, b, c, d = city.zones[:4]
    problem = problem_from_scenario(make_scenario({a: 3, b: -3, c: 2, d: -2},
                                                vans=city.van_depots[:2]))
    jobs = {1: Job(1, a, b, 3), 2: Job(2, c, d, 2)}
    initial = make_solution(problem, jobs, ((1, -1), (2, -2)))
    assert initial is not None
    return problem, initial

def test_exchange_preserves_quantities_and_changes_assignments():
    problem, initial = fixture()
    after, touched = neighbourhood.exchange_jobs(problem, initial, Random(0))
    assert after.routes == ((2, -2), (1, -1))
    assert touched == frozenset({1, 2})
    assert after.jobs == initial.jobs and after.missing == initial.missing
    assert initial.routes == ((1, -1), (2, -2))
    assert validate_plan(problem, build_plan(problem, after)) == []

@pytest.mark.parametrize('routes', [((), ()), ((1, -1), ()), ((1, -1, 2, -2), ())])
def test_exchange_needs_jobs_on_different_vans(routes):
    problem, initial = fixture()
    initial = make_solution(problem, initial.jobs, routes)
    assert neighbourhood.exchange_jobs(problem, initial, Random(0)) is None

def test_exchange_rejects_insufficient_capacity():
    problem, initial = fixture()
    problem.vans[1] = replace(problem.vans[1], capacity=2)
    initial = make_solution(problem, initial.jobs, initial.routes)
    assert initial is not None
    assert neighbourhood.exchange_jobs(problem, initial, Random(0)) is None

def test_exchange_keeps_onboard_jobs_with_their_van():
    problem, initial = fixture()
    problem.vans[0] = replace(problem.vans[0], load=3)
    jobs = dict(initial.jobs)
    jobs[1] = replace(jobs[1], source=None, van=0)
    initial = make_solution(problem, jobs, ((-1,), (2, -2)))
    assert initial is not None
    assert neighbourhood.exchange_jobs(problem, initial, Random(0)) is None

@pytest.mark.parametrize('seed', range(10))
def test_optional_moves_return_valid_plans(seed):
    from rebalancer.planning.greedy import greedy
    problem = problem_from_scenario(random_scenario(seed))
    current = greedy(problem)
    rng = Random(seed)
    for _ in range(50):
        move = neighbourhood.random_neighbour(problem, current, rng, allow_job_exchange=True)
        if move is not None:
            current = move[0]
            assert validate_plan(problem, build_plan(problem, current)) == []
