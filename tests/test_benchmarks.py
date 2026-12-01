"""Module 2: Miami demo files, our JSON format and fleet comparison."""

import json

import pytest

from rebalancer.benchmarks.adapters import native
from rebalancer.benchmarks.generate_demo import build_demos
from rebalancer.benchmarks.report import clock, route_sheets
from rebalancer.benchmarks.runner import compare_fleets, run_algorithm, with_fleet
from rebalancer.benchmarks.scenario_io import load_demos, parse_scenario
from rebalancer.optimization.solver import solve
from rebalancer.planning.problem import problem_from_scenario
from rebalancer.planning.validator import validate_plan


def test_files_match_the_generator_and_the_brief():
    files = load_demos()
    assert list(files) == ["miami_night", "miami_day", "miami_rush"]
    for expected in build_demos():
        scenario = files[expected.id]
        assert native.dump(scenario) == native.dump(expected)
        assert 150 <= sum(scenario.current.values()) <= 200
        assert sum(scenario.current.values()) == sum(scenario.target.values())
        assert 2 <= len(scenario.vans) <= 5
        assert all(van.capacity == 10 for van in scenario.vans)
        assert scenario.events
    assert max(map(abs, files["miami_rush"].imbalance.values())) > 10


def test_embedded_city_gives_the_same_plan():
    scenario = load_demos()["miami_night"]
    copy = parse_scenario(json.loads(json.dumps(native.dump(scenario, embed_city=True))))
    plans = [solve(problem_from_scenario(s), "greedy") for s in (scenario, copy)]
    assert plans[0].routes == plans[1].routes


def test_custom_travel_times_are_used():
    raw = native.dump(load_demos()["miami_night"], embed_city=True)
    for road in raw["city"]["roads"]:
        road["minutes_by_slot"] = {"night": 1.0}
    problem = problem_from_scenario(parse_scenario(raw))
    path = problem.paths.find("gov_center", "bayfront")
    assert path.minutes == len(path.road_ids)
    plan = solve(problem, "sa", effort=0.02)
    assert validate_plan(problem, plan) == []


@pytest.mark.parametrize(
    "change",
    [
        {"format": "something-else"},
        {"zones": [{"id": "atlantis", "current": 1, "target": 1}]},
        {"zones": [{"id": "grove", "current": -1, "target": 1}]},
        {"vans": []},
        {"vans": [{"id": "V1", "start": "atlantis"}]},
        {"deadline_min": 0},
        {"closed_roads": ["no-road"]},
        {"events": [{"at_min": 1, "road_id": "no-road"}]},
    ],
)
def test_broken_files_are_rejected(change):
    with pytest.raises(ValueError):
        parse_scenario(native.dump(load_demos()["miami_night"]) | change)


def test_smaller_fleet_is_part_of_the_larger_one():
    scenario = load_demos()["miami_night"]
    starts = [[van.start for van in with_fleet(scenario, n).vans] for n in (2, 3, 4, 5, 7)]
    for small, large in zip(starts, starts[1:]):
        assert large[: len(small)] == small
    ids = [van.id for van in with_fleet(scenario, 7).vans]
    assert len(set(ids)) == 7


def test_runner_and_reports():
    scenario = load_demos()["miami_night"]
    result = run_algorithm(scenario, "greedy")
    assert result.runs == 1 and result.events.replans >= 1
    assert "Collins Avenue" not in route_sheets(scenario, result.best_plan)
    assert "Pick up" in route_sheets(scenario, result.best_plan)
    fleets = compare_fleets(scenario, "greedy", sizes=(2, 3, 4, 5), seeds=(1,))
    assert [fleet.van_count for fleet in fleets] == [2, 3, 4, 5]
    keys = [fleet.totals.key for fleet in fleets]
    assert keys == sorted(keys, reverse=True)


def test_clock_passes_midnight():
    assert clock(load_demos()["miami_night"], 0) == "01:00"
