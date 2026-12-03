"""Markdown reports based on routes and metrics replayed by the v2 evaluator."""

from __future__ import annotations

from statistics import mean
from typing import Any

from rebalancer.benchmarks.runner import FleetResult, Run


def _table(header: list[str], rows: list[list[str]]) -> str:
    def line(cells: list[str]) -> str:
        return "| " + " | ".join(cell.replace("|", r"\|").replace("\n", " ") for cell in cells) + " |"
    return "\n".join([line(header), line(["---"] * len(header)), *(line(row) for row in rows)])


def run_report(run: Run) -> str:
    totals = run.totals
    sections = [
        f"Complete: {'yes' if totals.complete else 'no'}",
        f"Unmet target: {totals.missing}",
        f"Metric 1, max van time: {totals.makespan_min:.2f} min",
        f"Metric 2, total distance: {totals.km:.2f} km",
        f"Reroutes: {totals.reroutes}",
    ]
    if run.unexported_km > 1e-6:
        sections.append(
            f"Simulation drove another {run.unexported_km:.2f} km ending at junctions. "
            "Benchmark v2 records legs ending at stations."
        )
    routes = run.evaluation["routes"]
    sections.extend(["", "### Allocation", "", _table(
        ["Van", "Stations in order"],
        [[route["truck_id"], " → ".join(v["station_id"] for v in route["visits"]) or "Idle"]
         for route in routes],
    )])
    for route in routes:
        if not route["visits"]:
            continue
        sections.extend([
            "", f"### {route['truck_id']} · {route['distance_km']:.2f} km · {route['minutes']:.2f} min", "",
        ])
        rows = []
        previous = 0
        for visit in route["visits"]:
            end = visit["edges_traversed"]
            roads = route["traversals"][previous:end]
            path = " → ".join(
                f"{edge['edge_id']} ({edge['arrive_minute'] - edge['depart_minute']:.2f} min)"
                for edge in roads
            )
            previous = end
            rows.append([
                visit["station_id"], str(visit["pickup"]), str(visit["drop"]),
                path or "Already at station", f"{visit['at_minute']:.2f}", str(visit["load_after"]),
            ])
        sections.append(_table(["Station", "Pickup", "Drop", "Roads (time)", "Arrival (min)", "Load"], rows))
    return "\n".join(sections)


def comparison(rows: list[tuple[str, tuple[Run, ...]]]) -> str:
    entries = []
    for name, runs in rows:
        # PB-15: The time column belongs to the distance-ranked winner.
        best = min(runs, key=lambda run: run.totals.key).totals
        entries.append([
            name, f"{sum(run.totals.complete for run in runs)}/{len(runs)}",
            str(best.missing), f"{best.km:.2f}", f"{best.makespan_min:.2f}",
            f"{mean(run.runtime_s for run in runs):.3f}",
        ])
    return _table(["Method", "Complete runs", "Best unmet", "Best km", "Best max min", "Mean runtime (s)"], entries)


def fleet_report(results: list[FleetResult]) -> str:
    rows = []
    for result in results:
        totals = result.run.totals
        rows.append([
            str(result.van_count), str(result.used_vans), "yes" if totals.complete else "no",
            str(totals.missing), f"{totals.km:.2f}", f"{totals.makespan_min:.2f}",
        ])
    return _table(["Vans", "Used", "Complete", "Unmet", "Distance (km)", "Max time (min)"], rows)


def suite_report(summary: dict[str, Any]) -> str:
    sections = [
        "# Benchmark v2 results",
        f"{summary['cases']} scenarios · seed {summary['seed']} · effort {summary['effort']}.",
        "Our routes use explicit road IDs. The supplied Greedy baseline uses evaluator routing.",
        "Mean distance and time below use complete runs. The CSV records any additional distance ending at junctions.",
    ]
    for level in dict.fromkeys(group["level"] for group in summary["groups"]):
        rows = []
        for group in summary["groups"]:
            if group["level"] != level:
                continue
            km, minutes = group["mean_complete_km"], group["mean_complete_minutes"]
            rows.append([
                group["name"], f"{group['complete']}/{group['cases']}", f"{group['mean_unmet']:.2f}",
                f"{km:.2f}" if km is not None else "—",
                f"{minutes:.2f}" if minutes is not None else "—",
                f"{group['mean_runtime_s']:.3f}",
            ])
        sections.extend([f"## {level.title()}", _table(
            ["Method", "Complete", "Mean unmet", "Mean complete km", "Mean complete max min", "Runtime (s)"],
            rows,
        )])
    return "\n\n".join(sections) + "\n"
