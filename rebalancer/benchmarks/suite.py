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
from rebalancer.benchmarks.runner import BASELINES, baseline_totals, checked_totals
from rebalancer.benchmarks.scenario_io import load_case
from rebalancer.optimization.solver import ALGORITHMS, solve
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
    """All methods on one case, each with its official score."""
    case_id, seed, effort = task
    scenario = load_case(case_id)
    problem = problem_from_scenario(scenario)
    entry = official.case_index()[case_id]
    rows = []
    for method in METHODS:
        if method.startswith("baseline_"):
            totals, runtime = baseline_totals(scenario, method.removeprefix("baseline_"))
        else:
            plan = solve(problem, method, seed, effort)
            totals, runtime = checked_totals(scenario, problem, plan), plan.runtime_s
        rows.append(
            {
                "case_id": case_id,
                "difficulty": entry["difficulty"],
                "period": entry["period"],
                "method": method,
                "score": round(totals.score, 6),
                "unmet_target": totals.missing,
                "uncollected": totals.uncollected,
                "distance_km": round(totals.km, 6),
                "max_van_minutes": round(totals.makespan_min, 6),
                "runtime_s": round(runtime, 4),
                "unavoidable_unmet": entry["minimum_unmet_from_global_supply"],
            }
        )
    return rows


def run_suite(
    case_ids: Iterable[str],
    seed: int = 1,
    effort: float = 1.0,
    workers: int | None = None,
    progress: Callable[[int, int], None] = lambda done, total: None,
) -> list[dict[str, Any]]:
    tasks = [(case_id, seed, effort) for case_id in case_ids]
    rows: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for done, result in enumerate(pool.map(run_case, tasks), start=1):
            rows.extend(result)
            progress(done, len(tasks))
    return rows


def summarise(rows: list[dict[str, Any]], **settings: Any) -> dict[str, Any]:
    """Mean values per level and method, plus wins per case."""
    best_by_case: dict[str, float] = {}
    for row in rows:
        score = round(row["score"], 3)
        best_by_case[row["case_id"]] = min(best_by_case.get(row["case_id"], score), score)

    groups = []
    for level in ("all", *LEVELS):
        for method, name in METHODS.items():
            group = [
                row
                for row in rows
                if row["method"] == method and level in ("all", row["difficulty"])
            ]
            if not group:
                continue
            groups.append(
                {
                    "level": level,
                    "method": method,
                    "name": name,
                    "cases": len(group),
                    "mean_score": mean(row["score"] for row in group),
                    "mean_unmet": mean(row["unmet_target"] for row in group),
                    "mean_unavoidable_unmet": mean(row["unavoidable_unmet"] for row in group),
                    "mean_uncollected": mean(row["uncollected"] for row in group),
                    "mean_km": mean(row["distance_km"] for row in group),
                    "mean_max_van_minutes": mean(row["max_van_minutes"] for row in group),
                    "mean_runtime_s": mean(row["runtime_s"] for row in group),
                    # Ties count for every method that reaches the best score.
                    "best_or_tied": sum(
                        round(row["score"], 3) == best_by_case[row["case_id"]] for row in group
                    ),
                }
            )
    return {"cases": len(best_by_case), **settings, "groups": groups}


def save(rows: list[dict[str, Any]], summary: dict[str, Any]) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with CASES_FILE.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    SUMMARY_FILE.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")


def load_summary() -> dict[str, Any] | None:
    if not SUMMARY_FILE.is_file():
        return None
    return json.loads(SUMMARY_FILE.read_text(encoding="utf-8"))
