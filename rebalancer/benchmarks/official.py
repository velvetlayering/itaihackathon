"""Bridge to the shared benchmark: case list, official score and baseline.

The files in `benchmarks/` are an unchanged copy of the shared package. We call
its own `evaluate` function, so our reported scores are the official ones.
"""

from __future__ import annotations

import importlib.util
import json
from functools import lru_cache
from pathlib import Path
from types import ModuleType
from typing import Any

from rebalancer.core.models import Plan, Scenario

SHARED_DIR = Path(__file__).resolve().parents[2] / "benchmarks"


@lru_cache(maxsize=1)
def _module() -> ModuleType:
    path = SHARED_DIR / "benchmark.py"
    spec = importlib.util.spec_from_file_location("shared_benchmark", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@lru_cache(maxsize=1)
def case_index() -> dict[str, dict[str, Any]]:
    """Case id -> manifest entry, in the order of the manifest."""
    path = SHARED_DIR / "manifest.json"
    if not path.is_file():
        return {}
    manifest = json.loads(path.read_text(encoding="utf-8"))
    return {entry["id"]: entry for entry in manifest["cases"]}


def case_path(case_id: str) -> Path:
    return SHARED_DIR / case_index()[case_id]["file"]


def to_solution(scenario: Scenario, plan: Plan) -> dict[str, Any]:
    """Our plan in the solution format of the shared benchmark."""
    routes = []
    for route in plan.routes:
        stops: list[dict[str, Any]] = []
        for stop in route.stops:
            item: dict[str, Any] = {"station_id": stop.zone}
            if stop.zone != scenario.depot:
                if stop.delta > 0:
                    item["pickup"] = stop.delta
                if stop.delta < 0:
                    item["drop"] = -stop.delta
                if stop.collect:
                    item["collect"] = stop.collect
            stops.append(item)
        if stops:
            routes.append({"truck_id": route.van_id, "stops": stops})
    return {"routes": routes}


def evaluate(scenario: Scenario, plan: Plan) -> dict[str, Any]:
    """Official metrics. Raises ValueError when the plan breaks a rule."""
    return _module().evaluate(scenario.official_case, to_solution(scenario, plan))


def baseline(case: dict[str, Any], method: str) -> dict[str, Any]:
    """Official metrics of the two methods that come with the benchmark."""
    if method not in ("no_op", "greedy"):
        raise ValueError(f"Unknown baseline '{method}'")
    solution = {"routes": []} if method == "no_op" else _module().greedy(case)
    return _module().evaluate(case, solution)
