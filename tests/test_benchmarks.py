"""Integration with the immutable v2 cases and official evaluator."""

import json
from pathlib import Path

import pytest

from rebalancer.benchmarks import official, suite
from rebalancer.benchmarks.runner import compare_fleets, run_plan, with_fleet
from rebalancer.benchmarks.scenario_io import load_case, parse_scenario

REFERENCE = Path(__file__).resolve().parents[1] / "benchmarks" / "reference"


@pytest.mark.parametrize("reference", sorted(REFERENCE.glob("*.json")), ids=lambda path: path.stem)
def test_reference_cases_use_explicit_routes(reference):
    scenario = load_case(reference.stem)
    run = run_plan(scenario, "greedy")
    expected = json.loads(reference.read_text())["expected"]
    assert all("edge_ids" in stop for route in run.solution["routes"] for stop in route["stops"])
    assert run.evaluation["complete"] == expected["complete"]
    assert run.evaluation["unmet_target"] == expected["unmet_target"]
    # The reference solution often fixes a particular path; our path can be better.
    assert run.totals.km <= expected["distance_km"] + 1e-6


@pytest.mark.parametrize("case_id", ["easy_morning_s22", "hard_daytime_s11", "hard_evening_s11"])
@pytest.mark.parametrize("method", ["greedy", "sa", "tabu"])
def test_serialized_solutions_replay_after_replans(case_id, method):
    run = run_plan(load_case(case_id), method, effort=0.02)
    assert run.evaluation["complete"]
    assert any("edge_ids" in stop for route in run.solution["routes"] for stop in route["stops"])


def test_abandoned_drive_to_junction_is_reported():
    raw = load_case("edge_closure_detour").official_case
    scenario = parse_scenario({**raw, "deadline_minutes": 5})
    run = run_plan(scenario, "greedy")
    assert not run.totals.complete
    assert run.totals.missing == 6
    assert run.unexported_km == pytest.approx(1.0)
    assert run.totals.km == pytest.approx(1.5)


def test_fleet_keeps_existing_starts_and_an_idle_extra_van_is_an_option():
    scenario = load_case("easy_morning_s22")
    for size in (2, 3, 4):
        assert with_fleet(scenario, size).vans == with_fleet(scenario, size + 1).vans[:size]
    runs = compare_fleets(scenario, "greedy")
    assert [row.van_count for row in runs] == [2, 3, 4, 5]
    assert all(new.run.totals.key <= old.run.totals.key for old, new in zip(runs, runs[1:]))
    assert len(scenario.official_case["trucks"]) == len(scenario.vans) == 2


def test_suite_summary_uses_completeness_and_separate_routing_modes():
    cases = ["edge_closure_detour", "easy_morning_s22"]
    rows = suite.run_suite(cases, seed=1, effort=0.01, workers=1)
    summary = suite.summarise(rows, seed=1, effort=0.01, workers=1)
    assert len(rows) == 10 and summary["cases"] == 2
    assert {row["method"] for row in rows if row["routing"] == "evaluator"} == {"baseline_greedy"}
    assert all(g["mean_complete_km"] is None for g in summary["groups"] if not g["complete"])
    assert len(official.case_index()) == 1_000
