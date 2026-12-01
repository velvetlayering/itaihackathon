"""Module 4: the HTTP API."""

import pytest
from fastapi.testclient import TestClient

from rebalancer.web.api import app

client = TestClient(app)


def create(**changes):
    body = {"scenario_id": "miami_night", "algorithm": "greedy", "vans": 2} | changes
    response = client.post("/api/simulations", json=body)
    assert response.status_code == 200, response.text
    return response.json()


def post(state, action, body=None):
    response = client.post(f"/api/simulations/{state['id']}/{action}", json=body)
    assert response.status_code == 200, response.text
    return response.json()


def test_page_city_and_scenarios_are_available():
    assert client.get("/").status_code == 200
    city = client.get("/api/city").json()
    labels = [road["label"] for road in city["roads"]]
    assert len(labels) == len(set(labels)) > 50
    scenarios = client.get("/api/scenarios").json()
    groups = list(dict.fromkeys(scenario["group"] for scenario in scenarios))
    assert groups[:5] == [
        "Benchmark: easy", "Benchmark: medium", "Benchmark: hard", "Benchmark: edge",
        "Miami road demo",
    ]
    assert sum(s["group"].startswith("Benchmark") for s in scenarios) == 1000
    details = client.get("/api/scenarios/easy_night_s11").json()
    assert details["shared"] and details["to_collect"] > 0 and details["depot"] == "depot"


def test_closure_is_shown_in_two_stages_and_reset_clears_it():
    state = create()
    assert not state["finished"] and len(state["vans"]) == 2
    road = next(van["remaining_roads"][-1] for van in state["vans"] if van["remaining_roads"])
    state = post(state, "advance", {"minutes": 1})
    state = post(state, f"roads/{road}", {"action": "close", "reason": "road repairs"})
    assert road in state["closed"] and state["pending_reoptimise"]
    assert state["comparison"]["detour"] and state["comparison"]["final"] is None
    state = post(state, "reoptimise")
    assert not state["pending_reoptimise"] and state["comparison"]["final"]
    state = post(state, "reset")
    assert state["closed"] == [] and state["now_min"] == 0 and state["comparison"] is None


def test_simulation_runs_to_the_projected_result():
    state = create()
    expected = state["projection"]
    for _ in range(20):
        state = post(state, "advance", {"minutes": 60})
    assert state["finished"]
    assert state["driven_km"] == pytest.approx(expected["km"])
    assert all(zone["current"] == zone["target"] for zone in state["zones"])
    assert all(stop["done"] for van in state["vans"] for stop in van["stops"])
    assert state["events"][-1]["kind"] == "finish"


@pytest.mark.parametrize(
    ("path", "body", "status"),
    [
        ("/api/simulations", {"scenario_id": "nope"}, 404),
        ("/api/simulations", {"scenario_id": "miami_day", "vans": 6}, 422),
        ("/api/simulations", {"scenario_id": "miami_day", "seed": -1}, 422),
        ("/api/simulations/nope/advance", {"minutes": 1}, 404),
        ("/api/benchmark", {"scenario_id": "nope"}, 404),
        ("/api/fleet", {"scenario_id": "edge_no_fleet"}, 422),
        ("/api/day", {"scooters": 10}, 422),
    ],
)
def test_bad_requests_get_clear_errors(path, body, status):
    response = client.post(path, json=body)
    assert response.status_code == status and response.json()["detail"]


def test_unknown_road_is_rejected():
    state = create()
    url = f"/api/simulations/{state['id']}/roads/nope"
    assert client.post(url, json={"action": "close"}).status_code == 404


def test_day_slots_can_be_opened_in_the_live_view():
    reports = client.post("/api/day", json={"algorithm": "greedy"}).json()["reports"]
    assert [report["slot"] for report in reports] == ["morning", "daytime", "evening", "night"]
    state = create(scenario_id=reports[0]["scenario_id"], vans=3)
    assert state["scenario"]["id"] == "day-morning"


def test_benchmark_case_keeps_its_fleet_and_shows_the_official_score():
    state = create(scenario_id="easy_night_s11", vans=5, random_accidents=True)
    assert len(state["vans"]) == 2  # the case has two vans
    assert state["official_score"] == pytest.approx(state["projection"]["km"])
    road = next(van["remaining_roads"][0] for van in state["vans"] if van["remaining_roads"])
    state = post(state, f"roads/{road}", {"action": "close"})
    state = post(state, "reoptimise")
    for _ in range(4):
        state = post(state, "advance", {"minutes": 60})
    assert state["finished"] and state["accidents"] == []
    assert all(van["stops"][-1]["is_depot"] for van in state["vans"] if van["stops"])


def test_edge_cases_open_in_the_live_view():
    for case_id in ("edge_no_fleet", "edge_balanced", "edge_battery_collection"):
        state = create(scenario_id=case_id)
        state = post(state, "advance", {"minutes": 60})
        assert state["finished"], case_id


def test_benchmark_compares_our_algorithms_with_the_baselines():
    body = {"scenario_id": "edge_single_transfer", "runs": 1}
    data = client.post("/api/benchmark", json=body).json()
    assert [row["score"] for row in data["baselines"]] == [400, 4]
    assert [row["best"]["score"] for row in data["results"]] == [4, 4, 4]
    assert "summary" in client.get("/api/benchmark/summary").json()
