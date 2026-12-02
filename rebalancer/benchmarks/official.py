"""Bridge to benchmark v2: case list, official evaluator and baselines.

`benchmarks/` is an unchanged copy of the package from another team. We call
its own `evaluate`, so the reported metrics are the official ones.

We submit our solutions with explicit `edge_ids`, as the shared rules
recommend for full solutions: the evaluator then checks our own paths and
detours, and rejects a van that enters a closed road.
"""

from __future__ import annotations

import importlib.util
import json
from functools import lru_cache
from pathlib import Path
from types import ModuleType
from typing import Any

from rebalancer.core.models import Scenario
from rebalancer.simulation.engine import Simulation

SHARED_DIR = Path(__file__).resolve().parents[2] / "benchmarks"


@lru_cache(maxsize=1)
def _module() -> ModuleType:
    path = SHARED_DIR / "benchmark.py"
    spec = importlib.util.spec_from_file_location("benchmark_v2", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@lru_cache(maxsize=1)
def case_index() -> dict[str, dict[str, Any]]:
    """Case id -> manifest entry, in the order of the manifest."""
    path = SHARED_DIR / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    return {entry["id"]: entry for entry in manifest["cases"]}


def case_path(case_id: str) -> Path:
    return SHARED_DIR / case_index()[case_id]["file"]


def validate_case(case: dict[str, Any]) -> None:
    _module().validate_case(case)


def solution_from_simulation(simulation: Simulation) -> dict[str, Any]:
    """The stops that the vans really served, with the roads they really took.

    The simulation knows about a closure only when it happens and replans
    then, so these paths also show our dynamic replanning.
    """
    station = simulation.scenario.station_ids
    routes = []
    for van in simulation.vans:
        stops = []
        for visit in van.done:
            item: dict[str, Any] = {"station_id": station[visit.stop.zone]}
            if visit.stop.delta > 0:
                item["pickup"] = visit.stop.delta
            if visit.stop.delta < 0:
                item["drop"] = -visit.stop.delta
            item["edge_ids"] = list(visit.road_ids)
            stops.append(item)
        # A committed final drive can survive cancellation of the target stop.
        # A neutral stop allows the evaluator to replay it if it ends at a station.
        if van.trace_roads and van.node in station:
            stops.append({"station_id": station[van.node], "edge_ids": list(van.trace_roads)})
        if stops:
            routes.append({"truck_id": van.id, "stops": stops})
    return {"routes": routes}


def evaluate(scenario: Scenario, solution: dict[str, Any]) -> dict[str, Any]:
    """Official metrics. Raises ValueError when the solution breaks a rule."""
    return _module().evaluate(scenario.official_case, solution)


def baseline_solution(case: dict[str, Any], method: str) -> dict[str, Any]:
    """Solutions of the two methods that come with the benchmark."""
    if method == "no_op":
        return {"routes": []}
    if method == "greedy":
        return _module().greedy(case)
    raise ValueError(f"Unknown baseline '{method}'")
