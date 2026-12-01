"""Markdown reports for the presentation and the printed route sheets."""

from __future__ import annotations

from rebalancer.benchmarks.runner import AlgorithmResult, FleetResult
from rebalancer.core.models import Plan, Scenario
from rebalancer.optimization.solver import ALGORITHMS

REASON_TEXT = {
    "unreachable": "road closures cut the zone off from every van",
    "no_counterpart": "no matching surplus or deficit in the reachable area",
    "deadline": "no way to move them before the deadline was found",
    "on_board": "they stay in the van because no drop-off was possible",
}


def clock(scenario: Scenario, minutes: float) -> str:
    """Minutes from the start of the work as a time of day, like 08:05."""
    total = int(scenario.start_min + minutes + 0.5) % (24 * 60)
    return f"{total // 60:02d}:{total % 60:02d}"


def _table(header: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + " --- |" * len(header)]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(lines)


def allocation_table(scenario: Scenario, plan: Plan) -> str:
    rows = []
    for route in plan.routes:
        names = list(dict.fromkeys(scenario.city.places[s.zone].name for s in route.stops))
        moved = sum(stop.delta for stop in route.stops if stop.delta > 0)
        rows.append([route.van_id, ", ".join(names) or "No work", str(moved)])
    return _table(["Van", "Zones", "Scooters picked up"], rows)


def route_sheets(scenario: Scenario, plan: Plan) -> str:
    places, parts = scenario.city.places, []
    for route in plan.routes:
        parts.append(
            f"#### {route.van_id}: starts at {places[route.start].name}, "
            f"{route.km:.1f} km, {route.finish_min:.1f} min\n"
        )
        if not route.legs:
            parts.append("This van has no work.\n")
            continue
        rows = []
        for number, leg in enumerate(route.legs, start=1):
            action = "Pick up" if leg.stop.delta > 0 else "Drop off"
            rows.append(
                [
                    str(number),
                    places[leg.stop.zone].name,
                    f"{action} {abs(leg.stop.delta)}",
                    " > ".join(places[node].name for node in leg.path.nodes),
                    f"{leg.path.minutes:.1f}",
                    f"{leg.path.km:.1f}",
                    clock(scenario, leg.arrive_min),
                    str(leg.load_after),
                ]
            )
        header = ["Stop", "Zone", "Action", "Path", "Drive (min)", "km", "Arrival", "Load after"]
        parts.append(_table(header, rows) + "\n")
    return "\n".join(parts)


def unserved_text(scenario: Scenario, plan: Plan) -> str:
    if not plan.unserved:
        return "All imbalances are resolved."
    lines = ["The plan is incomplete:"]
    for item in plan.unserved:
        place = scenario.city.places.get(item.place)
        name = place.name if place else item.place
        kind = "on board" if item.reason == "on_board" else (
            "surplus" if item.amount > 0 else "deficit"
        )
        lines.append(f"- {name}: {abs(item.amount)} ({kind}), {REASON_TEXT[item.reason]}")
    return "\n".join(lines)


def benchmark_report(scenario: Scenario, results: list[AlgorithmResult]) -> str:
    """Comparison tables plus the full plan of the best algorithm."""
    to_move = -sum(amount for amount in scenario.imbalance.values() if amount < 0)
    parts = [
        f"## {scenario.name}\n",
        f"{scenario.description} {to_move} scooters are missing in deficit zones. "
        f"Work starts at {clock(scenario, 0)} and must end by "
        f"{clock(scenario, scenario.horizon_min)}.\n",
        "### Plans without road events\n",
        _table(
            ["Algorithm", "Runs", "Missing (best)", "Distance, best (km)",
             "Max van time, best (min)", "Missing (mean)", "Distance, mean ± std (km)",
             "Max van time, mean (min)", "Runtime, mean (s)"],
            [
                [
                    ALGORITHMS[r.algorithm], str(r.runs), str(r.best_missing),
                    f"{r.best_km:.1f}", f"{r.best_makespan_min:.1f}",
                    f"{r.mean_missing:.1f}", f"{r.mean_km:.1f} ± {r.std_km:.1f}",
                    f"{r.mean_makespan_min:.1f}", f"{r.mean_runtime_s:.2f}",
                ]
                for r in results
            ],
        ),
        "\n### Simulation of the best plan with scripted road events\n",
        "\n".join(
            f"- {clock(scenario, e.at_min)} (minute {e.at_min:.0f}): "
            f"{scenario.city.roads[e.road_id].name}, {e.action} ({e.reason})"
            for e in scenario.events
        )
        or "No events.",
        "",
        _table(
            ["Algorithm", "Missing", "Distance (km)", "Max van time (min)", "On time",
             "Full replans", "Accepted", "Slowest replan (s)"],
            [
                [
                    ALGORITHMS[r.algorithm], str(r.events_missing), f"{r.events_km:.1f}",
                    f"{r.events_makespan_min:.1f}", "yes" if r.events_on_time else "no",
                    str(r.replans), str(r.accepted_replans), f"{r.max_replan_s:.2f}",
                ]
                for r in results
            ],
        ),
    ]
    best = min(
        results, key=lambda r: (r.best_missing, round(r.best_km, 3), r.best_makespan_min)
    )
    parts += [
        f"\n### Best plan before road events ({ALGORITHMS[best.algorithm]})\n",
        unserved_text(scenario, best.best_plan) + "\n",
        allocation_table(scenario, best.best_plan) + "\n",
        route_sheets(scenario, best.best_plan),
    ]
    return "\n".join(parts)


def fleet_report(scenario: Scenario, results: list[FleetResult]) -> str:
    rows = [
        [str(r.van_count), str(r.used_vans), str(r.missing), f"{r.km:.1f}",
         f"{r.makespan_min:.1f}"]
        for r in results
    ]
    header = ["Vans available", "Vans used", "Missing scooters", "Distance (km)",
              "Max van time (min)"]
    return f"### {scenario.name}\n\n" + _table(header, rows) + "\n"
