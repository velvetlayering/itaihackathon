"""Turn domain objects into plain JSON for the browser."""

from __future__ import annotations

from typing import Any

from rebalancer.benchmarks.adapters.shared import COMPLETE_GRAPH
from rebalancer.benchmarks.report import REASON_TEXT, action_text, clock
from rebalancer.benchmarks.runner import AlgorithmResult, FleetResult, PlanTotals
from rebalancer.city.traffic import SLOT_MULTIPLIER
from rebalancer.core.models import City, Scenario, Unserved
from rebalancer.optimization.solver import ALGORITHMS
from rebalancer.simulation.day import SlotReport
from rebalancer.simulation.engine import Projection, Simulation, SimVan


def city_json(city: City) -> dict[str, Any]:
    return {
        "id": city.id,
        "name": city.name,
        "places": [
            {"id": p.id, "name": p.name, "kind": p.kind.value, "lat": p.lat, "lon": p.lon}
            for p in city.places.values()
        ],
        "roads": [
            {
                "id": r.id,
                "a": r.a,
                "b": r.b,
                "name": r.name,
                "type": r.type.value,
                "km": r.km,
                # Unique in lists: several roads could share a street name.
                "label": (
                    f"{city.places[r.a].name} to {city.places[r.b].name}"
                    if city.id == COMPLETE_GRAPH
                    else f"{r.name}: {city.places[r.a].name} to {city.places[r.b].name}"
                ),
            }
            for r in city.roads.values()
        ],
    }


def scenario_json(scenario: Scenario) -> dict[str, Any]:
    return {
        "id": scenario.id,
        "name": scenario.name,
        "description": scenario.description,
        "shared": scenario.official_case is not None,
        "slot": scenario.slot.value,
        "van_count": len(scenario.vans),
        "start_clock": clock(scenario, 0),
        "deadline_clock": clock(scenario, scenario.horizon_min),
        "horizon_min": scenario.horizon_min,
        "scooters": sum(scenario.current.values()),
        "to_move": -sum(a for a in scenario.imbalance.values() if a < 0),
        "to_collect": sum(scenario.collect.values()),
        "depot": scenario.depot,
        "traffic": {t.value: m for t, m in SLOT_MULTIPLIER[scenario.slot].items()},
    }


def _projection(value: Projection | None) -> dict[str, Any] | None:
    if value is None:
        return None
    return dict(vars(value))


def _unserved(scenario: Scenario, items: list[Unserved]) -> list[dict[str, Any]]:
    places = scenario.city.places
    return [
        {
            "name": places[item.place].name if item.place in places else item.place,
            "amount": item.amount,
            "on_board": item.reason == "on_board",
            "low_battery": item.low_battery,
            "reason": REASON_TEXT[item.reason],
        }
        for item in items
    ]


def _van(simulation: Simulation, van: SimVan) -> dict[str, Any]:
    scenario, places = simulation.scenario, simulation.city.places

    def stop_json(item, done: bool) -> dict[str, Any]:
        return {
            "done": done,
            "zone": item.stop.zone,
            "zone_name": places[item.stop.zone].name,
            "delta": item.stop.delta,
            "collect": item.stop.collect,
            "action": action_text(scenario, item.stop),
            "is_depot": item.stop.zone == scenario.depot,
            "path": [places[node].name for node in item.nodes],
            "nodes": list(item.nodes),
            "minutes": item.minutes,
            "km": item.km,
            "arrive_min": item.arrive_min,
            "arrive_clock": clock(scenario, item.arrive_min),
            "load_after": item.load_after,
        }

    planned = simulation.schedule(van)
    if van.road is not None:
        origin = van.road.other(van.heading)
        position = {
            "from": origin,
            "to": van.heading,
            "share": van.driven_km / van.road.km,
            "road_id": van.road.id,
        }
        where = f"{van.road.name}, towards {places[van.heading].name}"
    else:
        position = {"from": van.node, "to": van.node, "share": 0.0, "road_id": None}
        where = places[van.node].name
    return {
        "id": van.id,
        "status": van.status,
        "where": where,
        "position": position,
        "load": van.load + van.low,
        "capacity": van.capacity,
        "km": van.km,
        "finish_min": planned[-1].finish_min if planned else van.finish_min,
        "stops": [stop_json(item, True) for item in van.done]
        + [stop_json(item, False) for item in planned],
        "remaining_roads": simulation.remaining_roads(van),
    }


def simulation_json(simulation_id: str, simulation: Simulation) -> dict[str, Any]:
    scenario = simulation.scenario
    comparison = simulation.comparison
    zones = sorted(
        scenario.current.keys() | scenario.target.keys(),
        key=lambda zone: simulation.city.places[zone].name,
    )
    return {
        "id": simulation_id,
        "scenario": scenario_json(scenario),
        "algorithm": ALGORITHMS[simulation.algorithm],
        "now_min": simulation.now,
        "now_clock": clock(scenario, simulation.now),
        "service_min": scenario.service_min,
        "finished": simulation.finished,
        "pending_reoptimise": simulation.pending_reoptimise,
        "driven_km": simulation.total_km,
        "projection": _projection(simulation.projection()),
        "vans": [_van(simulation, van) for van in simulation.vans],
        "zones": [
            {
                "id": zone,
                "name": simulation.city.places[zone].name,
                "current": simulation.inventory.get(zone, 0),
                "target": scenario.target.get(zone, 0),
                "to_collect": simulation.remaining_collect.get(zone, 0),
            }
            for zone in zones
        ],
        "closed": sorted(simulation.conditions.closed),
        "jams": simulation.conditions.jams,
        "accidents": simulation.accident_roads,
        "unserved": _unserved(scenario, simulation.unserved),
        "comparison": comparison
        and {
            "cause": comparison.cause,
            "before": _projection(comparison.before),
            "detour": _projection(comparison.detour),
            "final": _projection(comparison.final),
            "accepted": comparison.accepted,
        },
        "events": [
            {"clock": clock(scenario, e.at_min), "kind": e.kind, "message": e.message}
            for e in simulation.events
        ],
    }


def totals_json(totals: PlanTotals) -> dict[str, Any]:
    return dict(vars(totals))


def algorithm_result_json(result: AlgorithmResult) -> dict[str, Any]:
    data = {k: v for k, v in vars(result).items() if k != "best_plan"}
    data["algorithm"] = ALGORITHMS[result.algorithm]
    data["best"] = totals_json(result.best)
    data["events"] = dict(vars(result.events)) if result.events else None
    return data


def fleet_result_json(result: FleetResult) -> dict[str, Any]:
    return {
        "van_count": result.van_count,
        "used_vans": result.used_vans,
        **totals_json(result.totals),
    }


def day_report_json(report: SlotReport) -> dict[str, Any]:
    data = {k: v for k, v in vars(report).items() if k not in ("scenario", "plan")}
    data["slot"] = report.slot.value
    data["scenario_id"] = report.scenario.id
    data["window"] = (
        f"{clock(report.scenario, 0)} to "
        f"{clock(report.scenario, report.scenario.horizon_min)}"
    )
    return data
