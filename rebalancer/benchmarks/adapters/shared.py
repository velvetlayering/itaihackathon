"""Adapter for the shared benchmark in the top-level `benchmarks/` folder.

The benchmark has straight-line distances instead of roads. We turn each case
into a complete graph: one road between every two places, with the same length
and speed. A* then returns the direct road, so distances match the benchmark
exactly. Road closures also work: a closed connection gives a detour through
another place. Closures are our extension and are not part of the score.

The clock time is our assumption: the benchmark only gives a period and a
shift length, so the work starts when the period starts.
"""

from __future__ import annotations

from itertools import combinations
from math import hypot
from typing import Any

from rebalancer.core.models import (
    SLOT_HOURS,
    City,
    Place,
    PlaceKind,
    Road,
    RoadType,
    Scenario,
    ScoreWeights,
    Slot,
    VanSpec,
)

DEPOT = "depot"
COMPLETE_GRAPH = "complete-graph"
KM_PER_DEGREE = 111.195  # only to place the points near (0, 0) on our map


def matches(raw: dict[str, Any]) -> bool:
    return raw.get("distance_model") == "euclidean_km"


def parse(raw: dict[str, Any]) -> Scenario:
    if raw["version"] != 1:
        raise ValueError("Unsupported version of the shared benchmark")
    stations, trucks = raw["stations"], raw["trucks"]
    slot = Slot(raw["period"])
    start = SLOT_HOURS[slot][0]
    longest_shift = max((truck["shift_minutes"] for truck in trucks), default=120)
    low_total = sum(s["collection_required"] for s in stations)
    collecting = f" {low_total} low-battery scooters must go to the depot." if low_total else ""
    return Scenario(
        id=raw["id"],
        name=raw["id"],
        description=(
            f"Shared benchmark, {raw['difficulty']}: {len(stations)} stations, "
            f"{len(trucks)} vans, straight-line distances and one depot.{collecting}"
        ),
        city=_build_city(raw),
        slot=slot,
        start_min=start,
        deadline_min=start + longest_shift,
        current={s["id"]: s["available"] for s in stations},
        target={s["id"]: s["target"] for s in stations},
        vans=[
            VanSpec(
                truck["id"],
                DEPOT,
                truck["capacity"],
                max_km=truck["max_distance_km"],
                shift_min=truck["shift_minutes"],
            )
            for truck in trucks
        ],
        service_min=0.0,
        service_per_scooter_min=raw["service_minutes_per_scooter"],
        depot=DEPOT,
        collect={
            s["id"]: s["collection_required"] for s in stations if s["collection_required"]
        },
        weights=ScoreWeights(
            missing=raw["weights"]["unmet_target"],
            uncollected=raw["weights"]["uncollected"],
        ),
        official_case=raw,
    )


def _build_city(raw: dict[str, Any]) -> City:
    if raw["weights"]["distance_km"] != 1:
        raise ValueError("The planner expects a distance weight of 1")
    points = {DEPOT: raw["depot"]} | {s["id"]: s for s in raw["stations"]}
    places = {
        place_id: Place(
            place_id,
            "Depot" if place_id == DEPOT else f"{place_id} ({point['kind']})",
            PlaceKind.JUNCTION if place_id == DEPOT else PlaceKind(point["kind"]),
            point["y_km"] / KM_PER_DEGREE,
            point["x_km"] / KM_PER_DEGREE,
        )
        for place_id, point in points.items()
    }
    roads = {}
    for (a, p), (b, q) in combinations(points.items(), 2):
        # A road cannot have length 0, even if two points are the same.
        km = max(hypot(p["x_km"] - q["x_km"], p["y_km"] - q["y_km"]), 1e-9)
        minutes = km / raw["speed_kmh"] * 60
        road_id = f"{a}--{b}"
        roads[road_id] = Road(
            road_id,
            a,
            b,
            f"Link {a} to {b}",
            RoadType.ARTERIAL,
            km,
            {slot: minutes for slot in Slot},
        )
    return City(COMPLETE_GRAPH, f"Benchmark map {raw['id']}", places, roads, [])
