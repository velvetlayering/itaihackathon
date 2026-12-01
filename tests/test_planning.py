"""Module 2: problem, Greedy and the validator."""

from dataclasses import replace

import pytest
from helpers import make_scenario, random_scenario

from rebalancer.core.models import Stop, Unserved, VanState
from rebalancer.optimization.solver import solve
from rebalancer.planning.greedy import greedy
from rebalancer.planning.problem import PlanningProblem, problem_from_scenario
from rebalancer.planning.solution import build_plan
from rebalancer.planning.validator import validate_plan


@pytest.mark.parametrize("seed", range(8))
def test_greedy_balances_every_zone(seed):
    problem = problem_from_scenario(random_scenario(seed))
    plan = build_plan(problem, greedy(problem))
    assert plan.complete
    assert validate_plan(problem, plan) == []


def test_imbalance_above_capacity_uses_several_visits():
    problem = problem_from_scenario(make_scenario({"ballpark": 25, "grove": -25}))
    plan = solve(problem, "greedy")
    visits = [stop for route in plan.routes for stop in route.stops if stop.zone == "ballpark"]
    assert len(visits) == 3 and plan.complete
    assert validate_plan(problem, plan) == []


def test_every_stop_takes_two_minutes_and_there_is_no_return():
    problem = problem_from_scenario(make_scenario({"ballpark": 3, "grove": -3}))
    plan = solve(problem, "greedy")
    first = problem.paths.find("gov_center", "ballpark")
    second = problem.paths.find("ballpark", "grove")
    assert plan.makespan_min == pytest.approx(first.minutes + second.minutes + 4)
    assert plan.total_km == pytest.approx(first.km + second.km)


def unserved(scenario):
    problem = problem_from_scenario(scenario)
    plan = solve(problem, "greedy")
    assert validate_plan(problem, plan) == []
    return {(item.place, item.amount, item.reason) for item in plan.unserved}


def test_reason_no_counterpart():
    assert unserved(make_scenario({"ballpark": 8, "grove": -5})) == {
        ("ballpark", 3, "no_counterpart")
    }
    assert unserved(make_scenario({"ballpark": 5, "grove": -8})) == {
        ("grove", -3, "no_counterpart")
    }


def test_reason_unreachable():
    scenario = make_scenario(
        {"ballpark": 5, "virginia_key": -2, "grove": -3},
        closed_roads=frozenset({"j_rick--virginia_key"}),
    )
    assert unserved(scenario) == {
        ("virginia_key", -2, "unreachable"),
        ("ballpark", 2, "no_counterpart"),
    }


def test_reason_deadline():
    assert unserved(make_scenario({"ballpark": 5, "um": -5}, horizon=5)) == {
        ("ballpark", 5, "deadline"),
        ("um", -5, "deadline"),
    }


def test_balanced_city_needs_no_work():
    problem = problem_from_scenario(make_scenario({}))
    plan = solve(problem, "sa")
    assert plan.complete and plan.total_km == 0 and plan.makespan_min == 0
    assert validate_plan(problem, plan) == []


def test_scooters_on_board_stay_in_their_van():
    base = problem_from_scenario(make_scenario({"grove": -4, "um": -2}))
    vans = [VanState("V1", "gov_center", load=4), VanState("V2", "airport", load=2)]
    problem = PlanningProblem(base.imbalance, vans, 600, 2, base.paths)
    for algorithm in ("greedy", "sa", "tabu"):
        plan = solve(problem, algorithm, effort=0.02)
        assert plan.complete and validate_plan(problem, plan) == []


def test_undeliverable_scooters_are_reported_on_board():
    base = problem_from_scenario(make_scenario({"ballpark": 6, "grove": -9}))
    vans = [VanState("V1", "gov_center", load=8)]
    problem = PlanningProblem({"grove": -3}, vans, 600, 2, base.paths)
    plan = solve(problem, "greedy")
    assert plan.unserved == [Unserved("V1", 5, "on_board")]
    assert validate_plan(problem, plan) == []


def test_validator_finds_broken_plans():
    problem = problem_from_scenario(make_scenario({"ballpark": 5, "grove": -5}))
    good = solve(problem, "greedy")
    assert validate_plan(problem, good) == []

    def with_first_leg(**changes):
        route = good.routes[0]
        legs = [replace(route.legs[0], **changes), *route.legs[1:]]
        return replace(good, routes=[replace(route, legs=legs)])

    assert validate_plan(problem, with_first_leg(stop=Stop("ballpark", 11)))
    assert validate_plan(problem, with_first_leg(arrive_min=0.5))
    assert validate_plan(problem, with_first_leg(load_after=1))
    assert validate_plan(problem, replace(good, routes=[replace(good.routes[0], km=1)]))
    assert validate_plan(problem, replace(good, unserved=[Unserved("um", 1, "deadline")]))
    assert validate_plan(problem, replace(good, routes=[]))

    used = set(good.routes[0].legs[0].path.road_ids)
    problem.paths.conditions.closed |= used
    assert any("is closed" in error for error in validate_plan(problem, good))
