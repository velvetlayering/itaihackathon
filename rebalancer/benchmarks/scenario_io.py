"""Load and save scenarios.

Two sources:
  - the shared benchmark in `benchmarks/` (1000 cases, loaded one by one)
  - our Miami demo scenarios with roads, traffic and closures (`demo_data/`)

A new file format needs one more adapter in `adapters/` and nothing else.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from rebalancer.benchmarks import official
from rebalancer.benchmarks.adapters import native, shared
from rebalancer.core.models import Scenario

DEMO_DIR = Path(__file__).parent / "demo_data"
DEMO_ORDER = ("miami_night", "miami_day", "miami_rush")

# Each adapter has `matches(raw) -> bool` and `parse(raw) -> Scenario`.
# The first adapter that matches is used.
ADAPTERS = [native, shared]


def parse_scenario(raw: dict[str, Any]) -> Scenario:
    for adapter in ADAPTERS:
        if adapter.matches(raw):
            scenario = adapter.parse(raw)
            check_scenario(scenario)
            return scenario
    raise ValueError("Unknown benchmark format. Add an adapter for it.")


def load_scenario(path: str | Path) -> Scenario:
    return parse_scenario(json.loads(Path(path).read_text(encoding="utf-8")))


def save_scenario(scenario: Scenario, path: str | Path, embed_city: bool = False) -> None:
    raw = native.dump(scenario, embed_city)
    Path(path).write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")


def load_demos() -> dict[str, Scenario]:
    """The Miami demo scenarios, from the simplest to the hardest."""
    scenarios = (load_scenario(path) for path in DEMO_DIR.glob("*.json"))
    by_id = {scenario.id: scenario for scenario in scenarios}
    order = sorted(by_id, key=lambda i: (i not in DEMO_ORDER, DEMO_ORDER.index(i)
                                         if i in DEMO_ORDER else 0, i))
    return {scenario_id: by_id[scenario_id] for scenario_id in order}


@lru_cache(maxsize=32)
def load_case(case_id: str) -> Scenario:
    """One case of the shared benchmark. Only ids from the manifest are valid."""
    if case_id not in official.case_index():
        raise KeyError(case_id)
    return load_scenario(official.case_path(case_id))


def check_scenario(scenario: Scenario) -> None:
    """Reject broken input early, with a message that names the problem."""
    places, roads = scenario.city.places, scenario.city.roads
    for zone in scenario.current.keys() | scenario.target.keys() | scenario.collect.keys():
        if zone not in places:
            raise ValueError(f"Unknown zone '{zone}'")
        if scenario.current.get(zone, 0) < 0 or scenario.target.get(zone, 0) < 0:
            raise ValueError(f"Zone '{zone}' has a negative number of scooters")
    if len({van.id for van in scenario.vans}) != len(scenario.vans):
        raise ValueError("Van ids must be unique")
    for van in scenario.vans:
        if van.start not in places:
            raise ValueError(f"Van '{van.id}' starts at unknown place '{van.start}'")
        if van.capacity < 1:
            raise ValueError(f"Van '{van.id}' needs a capacity of at least 1")
    if scenario.depot is not None and scenario.depot not in places:
        raise ValueError(f"Unknown depot '{scenario.depot}'")
    if scenario.horizon_min <= 0:
        raise ValueError("The deadline must be later than the start")
    if scenario.service_min < 0:
        raise ValueError("The service time cannot be negative")
    for road_id in scenario.closed_roads | {event.road_id for event in scenario.events}:
        if road_id not in roads:
            raise ValueError(f"Unknown road '{road_id}'")
    for event in scenario.events:
        if event.action not in ("close", "open") or event.at_min < 0:
            raise ValueError(f"Bad event for road '{event.road_id}'")
