"""The served visualizer, JSON import, live closure and fleet API."""

from fastapi.testclient import TestClient
import pytest

from rebalancer.web.api import app

client = TestClient(app)


def fixture_case():
    response = client.get("/api/cases/edge_closure_detour")
    assert response.status_code == 200
    return response.json()


def test_root_serves_the_v2_visualizer_and_lists_only_v2_cases():
    page = client.get("/")
    assert page.status_code == 200
    assert "Scooter Rebalancer · Benchmark v2" in page.text
    assert "Solve case" in page.text
    case_list = client.get("/api/cases").json()
    assert len(case_list) == 1000
    assert client.get("/api/cases/miami_rush").status_code == 404
    assert fixture_case()["version"] == 2


def test_browser_can_solve_evaluate_and_add_a_closure():
    case = fixture_case()
    response = client.post("/api/solve", json={"case": case, "algorithm": "greedy"})
    assert response.status_code == 200
    run = response.json()
    assert run["evaluation"]["complete"]
    assert run["evaluation"]["distance_km"] == pytest.approx(4.9)
    assert run["evaluation"]["makespan_minutes"] == pytest.approx(8)
    assert run["reroutes"][0]["at_minute"] == 1
    solution = run["solution"]
    restored = client.post("/api/evaluate", json={"case": case, "solution": solution})
    assert restored.json() == run["evaluation"]

    changed = {**case, "events": [*case["events"], {"at_minute": 1.5, "edge_ids": ["X_C", "C_X"]}]}
    result = client.post("/api/solve", json={"case": changed, "algorithm": "greedy"}).json()
    assert result["evaluation"]["complete"] is False
    assert client.post("/api/evaluate", json={"case": changed, "solution": solution}).status_code == 422


def test_fleet_and_invalid_input():
    case = fixture_case()
    response = client.post("/api/fleet", json={"case": case, "algorithm": "greedy"})
    assert response.status_code == 200
    assert [row["vans"] for row in response.json()] == [2, 3, 4, 5]
    assert client.post("/api/fleet", json={"case": {**case, "version": 1}}).status_code == 422
    assert client.post("/api/solve", json={"case": case, "algorithm": "random"}).status_code == 422
    assert client.post("/api/evaluate", json={"case": case, "solution": {"extra": []}}).status_code == 422
