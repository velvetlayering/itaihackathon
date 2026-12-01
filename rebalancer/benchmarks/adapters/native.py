"""Our own JSON format. Use this file as the template for new adapters."""

from __future__ import annotations

from typing import Any

from rebalancer.city.miami import load_miami
from rebalancer.core.models import (
    DEFAULT_SERVICE_MIN,
    VAN_CAPACITY,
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

FORMAT = "scooter-rebalancing/1"


def matches(raw: dict[str, Any]) -> bool:
    return raw.get("format") == FORMAT


def parse(raw: dict[str, Any]) -> Scenario:
    if not raw["vans"]:
        raise ValueError("The scenario needs at least one van")
    return Scenario(
        id=raw["id"],
        name=raw["name"],
        description=raw.get("description", ""),
        city=_parse_city(raw["city"]),
        slot=Slot(raw["slot"]),
        start_min=float(raw["start_min"]),
        deadline_min=float(raw["deadline_min"]),
        service_min=float(raw.get("service_min", DEFAULT_SERVICE_MIN)),
        current={zone["id"]: int(zone["current"]) for zone in raw["zones"]},
        target={zone["id"]: int(zone["target"]) for zone in raw["zones"]},
        vans=[
            VanSpec(van["id"], van["start"], int(van.get("capacity", VAN_CAPACITY)))
            for van in raw["vans"]
        ],
        closed_roads=frozenset(raw.get("closed_roads", [])),
        events=[
            RoadEvent(
                float(event["at_min"]),
                event["road_id"],
                event.get("action", "close"),
                event.get("reason", "accident"),
            )
            for event in raw.get("events", [])
        ],
    )


def _parse_city(raw: str | dict[str, Any]) -> City:
    if raw == "miami":
        return load_miami()
    if isinstance(raw, str):
        raise ValueError(f"Unknown city '{raw}'")
    places = {
        p["id"]: Place(
            p["id"],
            p.get("name", p["id"]),
            PlaceKind(p.get("kind", "residential")),
            float(p["lat"]),
            float(p["lon"]),
        )
        for p in raw["places"]
    }
    roads = {}
    for r in raw["roads"]:
        road_id = r.get("id", f"{r['a']}--{r['b']}")
        if road_id in roads:
            raise ValueError(f"Duplicate road '{road_id}'")
        minutes = r.get("minutes_by_slot")
        if minutes:
            minutes = {Slot(slot): float(value) for slot, value in minutes.items()}
            if min(minutes.values()) <= 0:
                raise ValueError(f"Road '{road_id}' needs travel times above 0")
        roads[road_id] = Road(
            road_id,
            r["a"],
            r["b"],
            r.get("name", road_id),
            RoadType(r.get("type", "arterial")),
            float(r["km"]),
            minutes or None,
        )
    return City(
        raw.get("id", "custom"),
        raw.get("name", "Custom city"),
        places,
        roads,
        list(raw.get("van_depots", [])),
    )


def dump(scenario: Scenario, embed_city: bool = False) -> dict[str, Any]:
    if scenario.official_case is not None:
        raise ValueError("Cases of the shared benchmark have their own format")
    city = scenario.city
    embed_city = embed_city or city.id != "miami"
    return {
        "format": FORMAT,
        "id": scenario.id,
        "name": scenario.name,
        "description": scenario.description,
        "city": _dump_city(city) if embed_city else city.id,
        "slot": scenario.slot.value,
        "start_min": scenario.start_min,
        "deadline_min": scenario.deadline_min,
        "service_min": scenario.service_min,
        "zones": [
            {
                "id": zone,
                "current": scenario.current.get(zone, 0),
                "target": scenario.target.get(zone, 0),
            }
            for zone in sorted(scenario.current.keys() | scenario.target.keys())
        ],
        "vans": [
            {"id": van.id, "start": van.start, "capacity": van.capacity}
            for van in scenario.vans
        ],
        "closed_roads": sorted(scenario.closed_roads),
        "events": [
            {
                "at_min": event.at_min,
                "road_id": event.road_id,
                "action": event.action,
                "reason": event.reason,
            }
            for event in scenario.events
        ],
    }


def _dump_city(city: City) -> dict[str, Any]:
    roads = []
    for road in city.roads.values():
        item: dict[str, Any] = {
            "id": road.id,
            "a": road.a,
            "b": road.b,
            "name": road.name,
            "type": road.type.value,
            "km": road.km,
        }
        if road.minutes_by_slot:
            item["minutes_by_slot"] = {s.value: m for s, m in road.minutes_by_slot.items()}
        roads.append(item)
    return {
        "id": city.id,
        "name": city.name,
        "places": [
            {"id": p.id, "name": p.name, "kind": p.kind.value, "lat": p.lat, "lon": p.lon}
            for p in city.places.values()
        ],
        "roads": roads,
        "van_depots": city.van_depots,
    }
