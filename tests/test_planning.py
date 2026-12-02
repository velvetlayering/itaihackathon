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
    problem = problem_from_scenario(make_scenario({"n001": 25, "n012": -25}))
    plan = solve(problem, "greedy")
    visits = [stop for route in plan.routes for stop in route.stops if stop.zone == "n001"]
    assert len(visits) == 3 and plan.complete
    assert validate_plan(problem, plan) == []


def test_travel_only_and_no_return():
    problem = problem_from_scenario(make_scenario({"n001": 3, "n012": -3}))
    plan = solve(problem, "greedy")
    first = problem.paths.find("n000", "n001")
    second = problem.paths.find("n001", "n012")
    assert plan.makespan_min == pytest.approx(first.minutes + second.minutes)
    assert plan.total_km == pytest.approx(first.km + second.km)


def unserved(scenario):
    problem = problem_from_scenario(scenario)
    plan = solve(problem, "greedy")
    assert validate_plan(problem, plan) == []
    return {(item.place, item.amount, item.reason) for item in plan.unserved}


def test_reason_no_counterpart():
    assert unserved(make_scenario({"n001": 8, "n012": -5})) == {
        ("n001", 3, "no_counterpart")
    }
    assert unserved(make_scenario({"n001": 5, "n012": -8})) == {
        ("n012", -3, "no_counterpart")
    }


def test_reason_unreachable():
    scenario = make_scenario({"n001": 5, "n023": -2, "n012": -3})
    scenario.closed_roads = frozenset(r.id for r in scenario.city.roads.values() if r.b == "n023")
    assert unserved(scenario) == {
        ("n023", -2, "unreachable"),
        ("n001", 2, "no_counterpart"),
    }


def test_reason_deadline():
    assert unserved(make_scenario({"n001": 5, "n022": -5}, horizon=5)) == {
        ("n001", 5, "deadline"),
        ("n022", -5, "deadline"),
    }


def test_balanced_city_needs_no_work():
    problem = problem_from_scenario(make_scenario({}))
    plan = solve(problem, "sa")
    assert plan.complete and plan.total_km == 0 and plan.makespan_min == 0
    assert validate_plan(problem, plan) == []


def test_scooters_on_board_stay_in_their_van():
    base = problem_from_scenario(make_scenario({"n012": -4, "n022": -2}))
    vans = [VanState("V1", "n000", load=4), VanState("V2", "n020", load=2)]
    problem = PlanningProblem(base.imbalance, vans, 600, 2, base.paths)
    for algorithm in ("greedy", "sa", "tabu"):
        plan = solve(problem, algorithm, effort=0.02)
        assert plan.complete and validate_plan(problem, plan) == []


def test_undeliverable_scooters_are_reported_on_board():
    base = problem_from_scenario(make_scenario({"n001": 6, "n012": -9}))
    vans = [VanState("V1", "n000", load=8)]
    problem = PlanningProblem({"n012": -3}, vans, 600, 2, base.paths)
    plan = solve(problem, "greedy")
    assert plan.unserved == [Unserved("V1", 5, "on_board")]
    assert validate_plan(problem, plan) == []


def test_validator_finds_broken_plans():
    problem = problem_from_scenario(make_scenario({"n001": 5, "n012": -5}))
    good = solve(problem, "greedy")
    assert validate_plan(problem, good) == []

    def with_first_leg(**changes):
        route = good.routes[0]
        legs = [replace(route.legs[0], **changes), *route.legs[1:]]
        return replace(good, routes=[replace(route, legs=legs)])

    assert validate_plan(problem, with_first_leg(stop=Stop("n001", 11)))
    assert validate_plan(problem, with_first_leg(arrive_min=0.5))
    assert validate_plan(problem, with_first_leg(load_after=1))
    assert validate_plan(problem, replace(good, routes=[replace(good.routes[0], km=1)]))
    assert validate_plan(problem, replace(good, unserved=[Unserved("n022", 1, "deadline")]))
    assert validate_plan(problem, replace(good, routes=[]))

    used = set(good.routes[0].legs[0].path.road_ids)
    problem.paths.conditions.closed |= used
    assert any("is closed" in error for error in validate_plan(problem, good))
