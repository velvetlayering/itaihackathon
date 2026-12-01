"""Markdown reports for the presentation and the printed route sheets."""

from __future__ import annotations

from typing import Any

from rebalancer.benchmarks.runner import (
    BASELINES,
    AlgorithmResult,
    FleetResult,
    baseline_totals,
)
from rebalancer.core.models import Plan, Scenario, Stop
from rebalancer.optimization.solver import ALGORITHMS

REASON_TEXT = {
    "unreachable": "road closures cut the zone off from every van",
    "no_counterpart": "no matching surplus or deficit in the reachable area",
    "limits": "no way to move them within the time, distance and capacity limits was found",
    "on_board": "they stay in the van because no drop-off was possible",
}


def action_text(scenario: Scenario, stop: Stop) -> str:
    if stop.zone == scenario.depot:
        return f"Unload {stop.handled}" if stop.handled else "Return"
    actions = []
    if stop.delta:
        actions.append(f"{'Pick up' if stop.delta > 0 else 'Drop off'} {abs(stop.delta)}")
    if stop.collect:
        actions.append(f"Collect {stop.collect} low-battery")
    return ", ".join(actions)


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
        stops = [stop for stop in route.stops if stop.zone != scenario.depot]
        names = list(dict.fromkeys(scenario.city.places[s.zone].name for s in stops))
        moved = sum(stop.delta for stop in stops if stop.delta > 0)
        row = [route.van_id, ", ".join(names) or "No work", str(moved)]
        if scenario.collect:
            row.append(str(sum(stop.collect for stop in stops)))
        rows.append(row)
    header = ["Van", "Zones", "Scooters picked up"]
    if scenario.collect:
        header.append("Low-battery collected")
    return _table(header, rows)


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
            rows.append(
                [
                    str(number),
                    places[leg.stop.zone].name,
                    action_text(scenario, leg.stop),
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
    total = sum(abs(item.amount) for item in plan.unserved)
    lines = [
        f"{total} scooters stay unserved. Every zone is listed. A surplus without a "
        "matching deficit needs no work:"
    ]
    for item in plan.unserved:
        place = scenario.city.places.get(item.place)
        name = place.name if place else item.place
        kind = "on board" if item.reason == "on_board" else (
            "low battery" if item.low_battery else
            "surplus" if item.amount > 0 else "deficit"
        )
        lines.append(f"- {name}: {abs(item.amount)} ({kind}), {REASON_TEXT[item.reason]}")
    return "\n".join(lines)


def benchmark_report(
    scenario: Scenario, results: list[AlgorithmResult], with_routes: bool = True
) -> str:
    """Comparison tables, and optionally the full plan of the best algorithm."""
    is_shared = scenario.official_case is not None
    to_move = -sum(amount for amount in scenario.imbalance.values() if amount < 0)
    work = f"{to_move} scooters are missing in deficit zones."
    if not is_shared:
        work += (
            f" Work starts at {clock(scenario, 0)} and must end by "
            f"{clock(scenario, scenario.horizon_min)}."
        )
    rows = []
    if is_shared:
        for method, name in BASELINES.items():
            totals, runtime = baseline_totals(scenario, method)
            rows.append(
                [name, "1", f"{totals.score:.1f}", f"{totals.score:.1f} ± 0.0",
                 str(totals.missing), str(totals.uncollected), f"{totals.km:.1f}",
                 f"{totals.makespan_min:.1f}", f"{runtime:.2f}"]
            )
    for r in results:
        score = [f"{r.best.score:.1f}", f"{r.mean_score:.1f} ± {r.std_score:.1f}"]
        if not is_shared:
            score = [f"{r.mean_km:.1f} ± {r.std_km:.1f}"]
        middle = [str(r.best.missing)]
        if is_shared:
            middle.append(str(r.best.uncollected))
        rows.append(
            [ALGORITHMS[r.algorithm], str(r.runs), *score, *middle,
             f"{r.best.km:.1f}", f"{r.best.makespan_min:.1f}", f"{r.mean_runtime_s:.2f}"]
        )
    if is_shared:
        header = ["Method", "Runs", "Official score, best", "Official score, mean ± std",
                  "Unmet (best run)", "Uncollected (best run)", "Distance, best run (km)",
                  "Max van time, best run (min)", "Runtime, mean (s)"]
    else:
        header = ["Method", "Runs", "Distance, mean ± std (km)", "Missing (best run)",
                  "Distance, best run (km)", "Max van time, best run (min)",
                  "Runtime, mean (s)"]
    parts = [f"## {scenario.name}\n", f"{scenario.description} {work}\n", _table(header, rows)]

    if scenario.events:
        parts += [
            "\n### Best plan with scripted road events\n",
            "\n".join(
                f"- {clock(scenario, e.at_min)} (minute {e.at_min:.0f}): "
                f"{scenario.city.roads[e.road_id].name}, {e.action} ({e.reason})"
                for e in scenario.events
            ),
            "",
            _table(
                ["Method", "Missing", "Distance (km)", "Max van time (min)", "On time",
                 "Full replans", "Accepted", "Slowest replan (s)"],
                [
                    [ALGORITHMS[r.algorithm], str(r.events.missing), f"{r.events.km:.1f}",
                     f"{r.events.makespan_min:.1f}", "yes" if r.events.on_time else "no",
                     str(r.events.replans), str(r.events.accepted_replans),
                     f"{r.events.max_replan_s:.2f}"]
                    for r in results
                    if r.events
                ],
            ),
        ]
    if with_routes:
        best = min(results, key=lambda r: r.best.key)
        parts += [
            f"\n### Best plan ({ALGORITHMS[best.algorithm]})\n",
            unserved_text(scenario, best.best_plan) + "\n",
            allocation_table(scenario, best.best_plan) + "\n",
            route_sheets(scenario, best.best_plan),
        ]
    return "\n".join(parts) + "\n"


def fleet_report(scenario: Scenario, results: list[FleetResult]) -> str:
    shared = scenario.official_case is not None
    header = ["Vans available", "Vans used", "Missing scooters", "Distance (km)",
              "Max van time (min)"]
    if shared:
        header[3:3] = ["Uncollected"]
        header.append("Score")
    rows = []
    for r in results:
        row = [str(r.van_count), str(r.used_vans), str(r.totals.missing),
               f"{r.totals.km:.1f}", f"{r.totals.makespan_min:.1f}"]
        if shared:
            row[3:3] = [str(r.totals.uncollected)]
            row.append(f"{r.totals.score:.1f}")
        rows.append(row)
    return f"### {scenario.name}\n\n" + _table(header, rows) + "\n"


def suite_report(summary: dict[str, Any]) -> str:
    """Tables for the full run over the shared benchmark."""
    parts = [
        "# Shared benchmark, all cases\n",
        f"{summary['cases']} cases, one run per method and case (seed {summary['seed']}, "
        f"effort {summary['effort']:g}), {summary['workers']} parallel processes. "
        "Scores come from the official `evaluate` function, and lower is better. "
        "Runtimes are wall-clock times under parallel load. "
        "Created with `python -m rebalancer suite`.\n",
        "Score = 100 x unmet target + 50 x uncollected + distance in km. Unavoidable unmet "
        "target is the lower bound from the total supply, taken from the benchmark "
        "manifest. The real minimum can be higher because of the route limits.\n",
    ]
    for level in dict.fromkeys(group["level"] for group in summary["groups"]):
        groups = [group for group in summary["groups"] if group["level"] == level]
        title = "All levels" if level == "all" else level.capitalize()
        parts.append(f"## {title}: {groups[0]['cases']} cases\n")
        parts.append(
            f"Mean unavoidable unmet target: {groups[0]['mean_unavoidable_unmet']:.2f}\n"
        )
        parts.append(
            _table(
                ["Method", "Mean score", "Mean unmet", "Mean uncollected",
                 "Mean distance (km)", "Mean max van time (min)", "Mean runtime (s)",
                 "Best or tied"],
                [
                    [g["name"], f"{g['mean_score']:.1f}", f"{g['mean_unmet']:.2f}",
                     f"{g['mean_uncollected']:.2f}", f"{g['mean_km']:.1f}",
                     f"{g['mean_max_van_minutes']:.1f}", f"{g['mean_runtime_s']:.3f}",
                     str(g["best_or_tied"])]
                    for g in groups
                ],
            )
            + "\n"
        )
    return "\n".join(parts)
