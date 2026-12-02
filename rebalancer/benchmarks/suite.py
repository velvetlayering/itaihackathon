"""Run every case of the shared benchmark and summarise the results.

Cases run in parallel processes. This changes only the measured runtime, never
the plans: a plan depends on the case, the seed and the effort.
"""

from __future__ import annotations

import csv
import json
from collections.abc import Callable, Iterable
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import mean
from typing import Any

from rebalancer.benchmarks import official
from rebalancer.benchmarks.runner import BASELINES, run_baseline, run_plan
from rebalancer.benchmarks.scenario_io import load_case
from rebalancer.optimization.solver import ALGORITHMS
from rebalancer.planning.problem import problem_from_scenario

RESULTS_DIR = Path(__file__).resolve().parents[2] / "docs" / "results"
SUMMARY_FILE = RESULTS_DIR / "shared_summary.json"
CASES_FILE = RESULTS_DIR / "shared_cases.csv"
LEVELS = ("easy", "medium", "hard", "edge")

METHODS = {
    **{f"baseline_{key}": name for key, name in BASELINES.items()},
    "greedy": "Greedy (ours)",
    "sa": ALGORITHMS["sa"],
    "tabu": ALGORITHMS["tabu"],
}


def run_case(task: tuple[str, int, float]) -> list[dict[str, Any]]:
    """Record both v2 metrics, completeness and the routing mode."""
    case_id, seed, effort = task
    scenario = load_case(case_id)
    problem = problem_from_scenario(scenario)
    # PB-14: Generated cases retain graph connectivity and usually have generous deadlines.
    entry = official.case_index()[case_id]
    rows = []
    for method in METHODS:
        run = (
            run_baseline(scenario, method.removeprefix("baseline_"))
            if method.startswith("baseline_")
            else run_plan(scenario, method, seed, effort, problem=problem)
        )
        totals = run.totals
        rows.append({
            "case_id": case_id,
            "difficulty": entry["difficulty"],
            "period": entry["period"],
            "method": method,
            "routing": "evaluator" if method == "baseline_greedy" else "explicit",
            "complete": totals.complete,
            "unmet_target": totals.missing,
            "distance_km": round(totals.km, 6),
            "makespan_minutes": round(totals.makespan_min, 6),
            "reroutes": totals.reroutes,
            "unexported_km": round(run.unexported_km, 6),
            "runtime_s": round(run.runtime_s, 4),
        })
    return rows


def run_suite(
    case_ids: Iterable[str],
    seed: int = 1,
    effort: float = 1.0,
    workers: int | None = None,
    progress: Callable[[int, int], None] = lambda done, total: None,
) -> list[dict[str, Any]]:
    tasks = [(case_id, seed, effort) for case_id in case_ids]
    if workers == 1:
        rows = []
        for done, task in enumerate(tasks, start=1):
            rows.extend(run_case(task))
            progress(done, len(tasks))
        return rows
    rows: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for done, result in enumerate(pool.map(run_case, tasks), start=1):
            rows.extend(result)
            progress(done, len(tasks))
    return rows


def summarise(rows: list[dict[str, Any]], **settings: Any) -> dict[str, Any]:
    groups = []
    for level in ("all", *LEVELS):
        for method, name in METHODS.items():
            group = [row for row in rows
                     if row["method"] == method and level in ("all", row["difficulty"])]
            if not group:
                continue
            complete = [row for row in group if row["complete"]]
            groups.append({
                "level": level,
                "method": method,
                "name": name,
                "routing": group[0]["routing"],
                "cases": len(group),
                "complete": len(complete),
                "mean_unmet": mean(row["unmet_target"] for row in group),
                "mean_complete_km": mean(row["distance_km"] for row in complete) if complete else None,
                "mean_complete_minutes": mean(row["makespan_minutes"] for row in complete) if complete else None,
                "mean_runtime_s": mean(row["runtime_s"] for row in group),
            })
    return {"benchmark_version": 2, "cases": len({row["case_id"] for row in rows}),
            **settings, "groups": groups}


def save(rows: list[dict[str, Any]], summary: dict[str, Any]) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with CASES_FILE.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    SUMMARY_FILE.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
