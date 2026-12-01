"""Module 3: neighbour moves, SA, Tabu and replanning."""

from collections import Counter
from random import Random

import pytest
from helpers import make_scenario, optimal_km, random_scenario

from rebalancer.optimization import neighbourhood
from rebalancer.optimization.replanning import detour, encode_stops, reoptimise
from rebalancer.optimization.solver import solve
from rebalancer.planning.greedy import greedy
from rebalancer.planning.problem import problem_from_scenario
from rebalancer.planning.solution import make_solution, route_stops
from rebalancer.planning.validator import validate_plan

# In each of these tasks Greedy misses the optimum, so the search has to work.
SMALL_TASKS = [
    {"lincoln": 6, "airport": 4, "design": -3, "brickell_fin": -7},
    {"vizcaya": 9, "dinner_key": 6, "convention": -12, "gov_center": -3},
    {"health": 2, "lincoln": 2, "brickell_stn": -1, "airport": -3},
    {"allapattah": 4, "grove_stn": 7, "grove": -9, "bay_village": -2},
    {"edgewater": 8, "south_pointe": 2, "ocean_drive": -8, "mimo": -2},
]


@pytest.mark.parametrize("algorithm", ["sa", "tabu"])
@pytest.mark.parametrize("task", SMALL_TASKS)
def test_small_tasks_reach_the_exact_optimum(algorithm, task):
    problem = problem_from_scenario(make_scenario(task))
    optimum = optimal_km(problem)
    assert greedy(problem).km > optimum + 0.01
    best = min(solve(problem, algorithm, seed).total_km for seed in range(2))
    assert best == pytest.approx(optimum, abs=1e-3)


@pytest.mark.parametrize("algorithm", ["sa", "tabu"])
@pytest.mark.parametrize("horizon", [600, 60])
def test_result_is_valid_repeatable_and_not_worse_than_greedy(algorithm, horizon):
    for seed in range(3):
        problem = problem_from_scenario(random_scenario(seed, horizon=horizon))
        first = solve(problem, algorithm, seed, effort=0.1)
        second = solve(problem, algorithm, seed, effort=0.1)
        assert validate_plan(problem, first) == []
        assert first.routes == second.routes
        if horizon == 600:
            assert first.complete
            assert first.total_km <= greedy(problem).km + 1e-3


def job_totals(solution):
    totals = Counter()
    for job in solution.jobs.values():
        totals[job.source] += job.qty
        totals[job.target] -= job.qty
    return +totals, -totals


@pytest.mark.parametrize(
    "move",
    [
        neighbourhood.move_job,
        neighbourhood.move_token,
        neighbourhood.move_block,
        neighbourhood.swap_targets,
        neighbourhood.split_job,
        neighbourhood.merge_jobs,
        neighbourhood.rebuild_zone,
    ],
)
def test_moves_keep_totals_and_cached_scores(move):
    problem = problem_from_scenario(random_scenario(5, scooters=40))
    rng = Random(0)
    solution = greedy(problem)
    totals = job_totals(solution)
    changed = 0
    for step in range(600):
        # Mix in splits so that merges have something to work on.
        result = (
            neighbourhood.split_job(problem, solution, rng)
            if move is neighbourhood.merge_jobs and step % 2
            else move(problem, solution, rng)
        )
        if result is None:
            continue
        solution, changed = result[0], changed + 1
        fresh = make_solution(problem, solution.jobs, solution.routes)
        assert fresh is not None
        assert fresh.key == solution.key and fresh.stats == solution.stats
        assert fresh.unassigned == solution.unassigned
        assert job_totals(solution) == totals
        assert all(job.qty > 0 for job in solution.jobs.values())
    assert changed > 0


def test_encoding_stops_keeps_the_route():
    problem = problem_from_scenario(random_scenario(3))
    plan = solve(problem, "sa", effort=0.1)
    stops = [route.stops for route in plan.routes]
    jobs, routes = encode_stops(problem, stops)
    decoded = [
        route_stops(problem, van, jobs, route) for van, route in zip(problem.vans, routes)
    ]
    assert decoded == stops


def test_detour_keeps_stops_and_avoids_the_closed_road():
    scenario = random_scenario(4)
    plan = solve(problem_from_scenario(scenario), "sa", effort=0.1)
    stops = [route.stops for route in plan.routes]
    closed = next(leg.path.road_ids[0] for r in plan.routes for leg in r.legs if leg.path.road_ids)
    scenario.closed_roads = frozenset({closed})
    problem = problem_from_scenario(scenario)
    new_plan, stops_changed = detour(problem, stops)
    assert not stops_changed
    assert validate_plan(problem, new_plan) == []


def test_unreachable_zone_gives_a_valid_partial_plan():
    scenario = make_scenario({"ballpark": 6, "virginia_key": -2, "grove": -4})
    plan = solve(problem_from_scenario(scenario), "sa", effort=0.1)
    scenario.closed_roads = frozenset({"j_rick--virginia_key"})
    problem = problem_from_scenario(scenario)
    new_plan, stops_changed = detour(problem, [route.stops for route in plan.routes])
    assert stops_changed
    assert validate_plan(problem, new_plan) == []
    assert ("virginia_key", "unreachable") in {(u.place, u.reason) for u in new_plan.unserved}


@pytest.mark.parametrize("seed", range(3))
def test_full_replan_is_accepted_only_when_better(seed):
    problem = problem_from_scenario(random_scenario(seed))
    start = solve(problem, "greedy")
    result = reoptimise(problem, [route.stops for route in start.routes], "sa", seed)
    old = (result.detour_missing, round(result.detour_km, 3), round(result.detour_makespan_min, 3))
    new = (result.new_missing, round(result.new_km, 3), round(result.new_makespan_min, 3))
    assert result.accepted == (new < old)
    assert validate_plan(problem, result.plan) == []
    best = [route.stops for route in result.plan.routes]
    assert not reoptimise(problem, best, "greedy").accepted or not result.accepted
