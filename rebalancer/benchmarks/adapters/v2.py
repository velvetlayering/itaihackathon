"""Adapter for benchmark v2 in the top-level `benchmarks/` folder.

A v2 case is a weighted road graph: directed roads with their own length and
travel time in each direction and period. Stations sit on some of the nodes.
We map it to our model like this:

    node             -> place (a station node is a zone, the others junctions)
    station id       -> name of its place; `Scenario.station_ids` maps back
    directed edge    -> directed `Road` with the times of all four periods
    truck            -> van that starts at its node, capacity 10, empty
    closure event    -> scripted closure at minute `at_minute`

Loading takes no time and vans do not have to return to a depot.
"""

from __future__ import annotations

from math import ceil, sqrt
from typing import Any

from rebalancer.core.models import (
    SLOT_HOURS,
    City,
    Place,
    PlaceKind,
    Road,
    RoadEvent,
    RoadType,
    Scenario,
    Slot,
    VanSpec,
)

KM_PER_DEGREE = 111.195  # only to place the points near (0, 0) on our maps


def parse(raw: dict[str, Any]) -> Scenario:
    stations = raw["stations"]
    by_node = {station["node_id"]: station for station in stations}
    if len(by_node) != len(stations):
        raise ValueError("Two stations on one node are not supported")
    slot = Slot(raw["period"])
    start = SLOT_HOURS[slot][0]
    closures = len(raw["events"])
    return Scenario(
        id=raw["id"],
        name=raw["id"],
        description=(
            f"Benchmark v2, {raw.get('difficulty', 'custom')}: {len(stations)} stations on a road graph "
            f"of {len(raw['nodes'])} nodes, {len(raw['trucks'])} vans, {closures} road "
            f"closure{'s' if closures != 1 else ''} during the work."
        ),
        city=_build_city(raw, by_node),
        slot=slot,
        start_min=start,
        deadline_min=start + raw["deadline_minutes"],
        current={s["node_id"]: s["available"] for s in stations},
        target={s["node_id"]: s["target"] for s in stations},
        vans=[
            # PB-06: A capacity of 10.0 passes case validation and can yield float pickups.
            VanSpec(truck["id"], truck["start_node_id"], truck["capacity"])
            for truck in raw["trucks"]
        ],
        service_min=0.0,
        events=[
            RoadEvent(float(event["at_minute"]), edge_id)
            for event in raw["events"]
            for edge_id in event["edge_ids"]
        ],
        official_case=raw,
        station_ids={node: station["id"] for node, station in by_node.items()},
    )


def _build_city(raw: dict[str, Any], by_node: dict[str, dict[str, Any]]) -> City:
    nodes = raw["nodes"]
    coordinates = _coordinates(nodes)
    places = {}
    for node in nodes:
        station = by_node.get(node["id"])
        x, y = coordinates[node["id"]]
        kind = PlaceKind.RESIDENTIAL if station is not None else PlaceKind.JUNCTION
        name = station["id"] if station else node["id"]
        places[node["id"]] = Place(node["id"], name, kind, y / KM_PER_DEGREE, x / KM_PER_DEGREE)
    roads = {}
    for edge in raw["edges"]:
        a, b = edge["from"], edge["to"]
        roads[edge["id"]] = Road(
            id=edge["id"],
            a=a,
            b=b,
            name=f"{places[a].name} to {places[b].name}",
            type=RoadType.ARTERIAL,
            km=edge["distance_km"],
            minutes_by_slot={Slot(period): m for period, m in edge["travel_minutes"].items()},
            directed=True,
        )
    van_starts = [truck["start_node_id"] for truck in raw["trucks"]]
    return City(f"v2-{raw['id']}", f"Road graph of {raw['id']}", places, roads, van_starts)


def _coordinates(nodes: list[dict[str, Any]]) -> dict[str, tuple[float, float]]:
    """Coordinates in km. Without them, a grid like the other team's visualizer."""
    if all(isinstance(node.get(axis), (int, float)) for node in nodes for axis in ("x_km", "y_km")):
        return {node["id"]: (node["x_km"], node["y_km"]) for node in nodes}
    columns = max(1, ceil(sqrt(len(nodes))))
    return {
        node["id"]: (float(i % columns), float(i // columns)) for i, node in enumerate(nodes)
    }
