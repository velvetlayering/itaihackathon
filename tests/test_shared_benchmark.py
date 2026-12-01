"""Module 2: rules, official scores and simulation of the shared benchmark."""

import hashlib
import json
from dataclasses import replace
from random import Random

import pytest

from rebalancer.benchmarks import official, suite
from rebalancer.benchmarks.report import allocation_table, benchmark_report, route_sheets
from rebalancer.benchmarks.runner import (
    baseline_totals,
    checked_totals,
    compare_fleets,
    run_algorithm,
)
from rebalancer.benchmarks.scenario_io import load_case
from rebalancer.core.models import Stop
from rebalancer.optimization import neighbourhood
from rebalancer.optimization.replanning import detour, encode_stops
from rebalancer.optimization.solver import solve
from rebalancer.planning.greedy import greedy
from rebalancer.planning.problem import problem_from_scenario
from rebalancer.planning.solution import make_solution, route_stops
from rebalancer.planning.validator import validate_plan
from rebalancer.simulation.engine import Simulation

EDGE_CASES = [case_id for case_id in official.case_index() if case_id.startswith("edge_")]
MIXED_CASES = [
    "easy_morning_s11", "easy_night_s11", "medium_evening_s22", "medium_night_s11",
    "hard_daytime_s11", "hard_night_s11",
]


def solved(case_id, algorithm="sa", effort=0.03):
    scenario = load_case(case_id)
    problem = problem_from_scenario(scenario)
    return scenario, problem, solve(problem, algorithm, 1, effort)


def test_copy_is_complete_and_unchanged():
    index = official.case_index()
    assert len(index) == 1000
    for case_id, entry in index.items():
        data = official.case_path(case_id).read_bytes()
        assert hashlib.sha256(data).hexdigest() == entry["sha256"], case_id


def test_unknown_case_is_rejected():
    with pytest.raises(KeyError):
        load_case("../manifest")


@pytest.mark.parametrize("case_id", EDGE_CASES)
@pytest.mark.parametrize("algorithm", ["greedy", "sa", "tabu"])
def test_edge_cases_are_at_least_as_good_as_the_reference(case_id, algorithm):
    scenario, problem, plan = solved(case_id, algorithm)
    reference = json.loads(
        (official.SHARED_DIR / "reference" / f"{case_id}.json").read_text()
    )
    totals = checked_totals(scenario, problem, plan)
    assert totals.score <= reference["expected"]["score"] + 1e-6


@pytest.mark.parametrize("case_id", MIXED_CASES)
@pytest.mark.parametrize("algorithm", ["greedy", "sa", "tabu"])
def test_plans_pass_both_checks_and_beat_the_benchmark_greedy(case_id, algorithm):
    scenario, problem, plan = solved(case_id, algorithm)
    totals = checked_totals(scenario, problem, plan)  # official and own checks agree
    assert totals.score < baseline_totals(scenario, "greedy")[0].score
    assert totals.missing >= official.case_index()[case_id]["minimum_unmet_from_global_supply"]


def test_validator_knows_the_depot_rules():
    _, problem, plan = solved("easy_night_s11")
    assert validate_plan(problem, plan) == []

    def with_route(index, **changes):
        routes = list(plan.routes)
        routes[index] = replace(routes[index], **changes)
        return replace(plan, routes=routes)

    used = next(i for i, route in enumerate(plan.routes) if route.legs)
    legs = plan.routes[used].legs
    no_return = validate_plan(problem, with_route(used, legs=legs[:-1]))
    assert any("does not return" in error for error in no_return)
    kept = replace(legs[-1], stop=Stop("depot", 0, 0))
    if legs[-1].stop.handled:
        errors = validate_plan(problem, with_route(used, legs=[*legs[:-1], kept]))
        assert any("unload everything" in error for error in errors)

    short = [replace(van, max_km=1.0) for van in problem.vans]
    assert any(
        "farther than allowed" in e for e in validate_plan(replace(problem, vans=short), plan)
    )
    tired = [replace(van, limit_min=5.0) for van in problem.vans]
    assert any(
        "after the deadline" in e for e in validate_plan(replace(problem, vans=tired), plan)
    )


@pytest.mark.parametrize(
    "move",
    [
        neighbourhood.move_job, neighbourhood.move_token, neighbourhood.move_block,
        neighbourhood.swap_targets, neighbourhood.split_job, neighbourhood.merge_jobs,
        neighbourhood.rebuild_zone, neighbourhood.serve_unassigned,
        neighbourhood.use_other_zone,
    ],
)
@pytest.mark.parametrize("case_id", ["medium_night_s11", "hard_daytime_s11"])
def test_moves_stay_valid_with_benchmark_rules(move, case_id):
    problem = problem_from_scenario(load_case(case_id))
    rng, solution = Random(1), greedy(problem)
    for step in range(150):
        function = neighbourhood.split_job if step % 3 == 0 else move
        result = function(problem, solution, rng)
        if result is None:
            continue
        solution = result[0]
        fresh = make_solution(problem, solution.jobs, solution.routes)
        assert fresh is not None
        assert (fresh.key, fresh.unassigned) == (solution.key, solution.unassigned)
        assert fresh.uncollected >= 0 and fresh.missing >= 0
        collected = {}
        for job in solution.jobs.values():
            if job.collect:
                collected[job.source] = collected.get(job.source, 0) + job.qty
        assert all(amount <= problem.collect[zone] for zone, amount in collected.items())


@pytest.mark.parametrize("case_id", ["easy_night_s11", "medium_night_s11"])
def test_encoding_keeps_routes_with_depot_visits(case_id):
    _, problem, plan = solved(case_id)
    stops = [route.stops for route in plan.routes]
    jobs, routes = encode_stops(problem, stops)
    decoded = [
        route_stops(problem, van, jobs, route) for van, route in zip(problem.vans, routes)
    ]
    assert decoded == stops
    same_plan, changed = detour(problem, stops)
    assert not changed and same_plan.total_km == pytest.approx(plan.total_km)


@pytest.mark.parametrize("step", [0.7, 1000])
@pytest.mark.parametrize("case_id", ["easy_night_s11", "medium_night_s11", "hard_evening_s11"])
def test_simulation_matches_the_plan(case_id, step):
    scenario, problem, plan = solved(case_id)
    totals = checked_totals(scenario, problem, plan)
    simulation = Simulation(scenario, plan)
    first = simulation.projection()
    while not simulation.finished:
        simulation.advance(step)
    for result in (first, simulation.projection()):
        assert result.km == pytest.approx(totals.km)
        assert result.makespan_min == pytest.approx(totals.makespan_min)
        assert (result.missing, result.uncollected) == (totals.missing, totals.uncollected)
    for van in simulation.vans:
        assert van.node == "depot" and van.load == van.low == 0


@pytest.mark.parametrize("seed", range(8))
def test_closures_on_benchmark_cases_never_break_the_rules(seed):
    """Stress test with a depot, low-battery scooters and van limits."""
    rng = Random(seed)
    case_id = ["easy_night_s11", "medium_night_s11", "easy_morning_s11"][seed % 3]
    scenario, _, plan = solved(case_id)
    simulation = Simulation(scenario, plan, seed=seed, replan_effort=0.02)

    def all_charged():
        return sum(simulation.inventory.values()) + sum(van.load for van in simulation.vans)

    def all_low():
        unloaded = -sum(
            visit.stop.collect
            for van in simulation.vans
            for visit in van.done
            if visit.stop.zone == "depot"
        )
        on_board = sum(van.low for van in simulation.vans)
        return sum(simulation.remaining_collect.values()) + on_board + unloaded

    charged, low = all_charged(), all_low()
    for _ in range(10):
        simulation.advance(rng.uniform(0.5, 9))
        used = [r for van in simulation.vans for r in simulation.remaining_roads(van)]
        if simulation.conditions.closed and rng.random() < 0.3:
            simulation.open_road(rng.choice(sorted(simulation.conditions.closed)))
        elif used:
            simulation.close_road(rng.choice(used))
        if simulation.replans and not simulation.finished:
            problem = simulation.current_problem()
            stops = [[leg.stop for leg in van.legs] for van in simulation.vans]
            repeated, _ = detour(problem, stops)
            assert validate_plan(problem, repeated) == []
        assert all_charged() == charged and all_low() == low
        for van in simulation.vans:
            assert van.load >= 0 and van.low >= 0
            assert van.load + van.low <= van.capacity
    simulation.run_to_end()
    assert all_charged() == charged and all_low() == low
    assert all(van.node == "depot" for van in simulation.vans)
    assert all(amount >= 0 for amount in simulation.remaining_collect.values())


def test_direct_links_match_the_benchmark_and_a_closure_gives_a_detour():
    scenario = load_case("easy_morning_s11")
    problem = problem_from_scenario(scenario)
    station = scenario.official_case["stations"][0]
    depot = scenario.official_case["depot"]
    direct = problem.paths.find("depot", "s000")
    km = ((station["x_km"] - depot["x_km"]) ** 2 + (station["y_km"] - depot["y_km"]) ** 2) ** 0.5
    assert direct.km == pytest.approx(km)
    assert direct.minutes == pytest.approx(km * 2)  # 30 km/h
    closed = problem_from_scenario(
        replace(scenario, closed_roads=frozenset({"depot--s000"}))
    )
    assert closed.paths.find("depot", "s000").km > km


@pytest.mark.parametrize("case_id", ["easy_evening_s11", "medium_evening_s11"])
def test_a_larger_fleet_never_looks_worse(case_id):
    results = compare_fleets(load_case(case_id), "sa", (2, 3, 4, 5), seeds=(1,), effort=0.02)
    assert [result.van_count for result in results] == [2, 3, 4, 5]
    for smaller, larger in zip(results, results[1:]):
        assert larger.totals.key <= smaller.totals.key


def test_suite_summary_and_reports():
    ids = ["edge_single_transfer", "easy_night_s11"]
    rows = suite.run_suite(ids, effort=0.01, workers=1)
    assert len(rows) == len(ids) * len(suite.METHODS)
    summary = suite.summarise(rows, seed=1, effort=0.01, workers=1)
    everything = [g for g in summary["groups"] if g["level"] == "all"]
    assert all(group["cases"] == 2 for group in everything)
    assert sum(group["best_or_tied"] for group in everything) >= 2

    scenario = load_case("easy_night_s11")
    result = run_algorithm(scenario, "greedy")
    text = benchmark_report(scenario, [result])
    assert "Official score" in text and "Greedy (benchmark)" in text
    assert "Low-battery collected" in allocation_table(scenario, result.best_plan)
    assert "Unload" in route_sheets(scenario, result.best_plan)
