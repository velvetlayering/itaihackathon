"""Load and save scenarios. See docs/benchmark_format.md for the JSON format.

When the shared benchmark of the course appears, add one adapter in
`rebalancer/benchmarks/adapters/`. Nothing else has to change.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from rebalancer.benchmarks.adapters import native
from rebalancer.core.models import Scenario

DATA_DIR = Path(__file__).parent / "data"
DIFFICULTY_ORDER = ("easy", "medium", "hard")

# Each adapter has `matches(raw) -> bool` and `parse(raw) -> Scenario`.
# The first adapter that matches is used.
ADAPTERS = [native]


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


def load_all() -> dict[str, Scenario]:
    """Every scenario in the data folder: easy, medium, hard, then the others."""
    scenarios = [load_scenario(path) for path in sorted(DATA_DIR.glob("*.json"))]

    def position(scenario: Scenario) -> tuple[int, str]:
        known = scenario.id in DIFFICULTY_ORDER
        return (DIFFICULTY_ORDER.index(scenario.id) if known else 99, scenario.id)

    return {scenario.id: scenario for scenario in sorted(scenarios, key=position)}


def check_scenario(scenario: Scenario) -> None:
    """Reject broken input early, with a message that names the problem."""
    places, roads = scenario.city.places, scenario.city.roads
    for zone in scenario.current.keys() | scenario.target.keys():
        if zone not in places:
            raise ValueError(f"Unknown zone '{zone}'")
        if scenario.current.get(zone, 0) < 0 or scenario.target.get(zone, 0) < 0:
            raise ValueError(f"Zone '{zone}' has a negative number of scooters")
    if not scenario.vans:
        raise ValueError("The scenario needs at least one van")
    if len({van.id for van in scenario.vans}) != len(scenario.vans):
        raise ValueError("Van ids must be unique")
    for van in scenario.vans:
        if van.start not in places:
            raise ValueError(f"Van '{van.id}' starts at unknown place '{van.start}'")
        if van.capacity < 1:
            raise ValueError(f"Van '{van.id}' needs a capacity of at least 1")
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
