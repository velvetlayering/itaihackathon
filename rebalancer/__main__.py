"""Command line entry points for the benchmark v2 planner."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from rebalancer.benchmarks import official, report, suite
from rebalancer.benchmarks.runner import (
    BASELINES,
    DEFAULT_SEEDS,
    compare_fleets,
    run_baseline,
    run_benchmark,
    run_plan,
)
from rebalancer.benchmarks.scenario_io import load_case, load_scenario
from rebalancer.core.models import Scenario
from rebalancer.optimization.solver import ALGORITHMS

SELECTED_CASES = [
    f"{level}_{period}_s11"
    for level in ("easy", "medium", "hard")
    for period in ("morning", "daytime", "evening", "night")
]


def _scenario(name: str) -> Scenario:
    if name in official.case_index():
        return load_case(name)
    if Path(name).is_file():
        return load_scenario(name)
    raise SystemExit(f"Unknown v2 case {name!r}. Use a manifest ID or a v2 JSON file.")


def _save(filename: str, text: str) -> None:
    suite.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    path = suite.RESULTS_DIR / filename
    path.write_text(text, encoding="utf-8")
    print(f"Saved {path}")


def _positive(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return value


def _effort(text: str) -> float:
    value = float(text)
    if not 0 < value <= 1:
        raise argparse.ArgumentTypeError("must be greater than 0 and at most 1")
    return value


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m rebalancer")
    commands = parser.add_subparsers(dest="command", required=True)

    serve = commands.add_parser("serve", help="start the v2 visualizer")
    serve.add_argument("--port", type=int, default=8000)

    plan = commands.add_parser("plan", help="plan and replay one benchmark v2 case")
    plan.add_argument("scenario", help="manifest case ID or v2 JSON file")
    plan.add_argument("--algorithm", choices=ALGORITHMS, default="sa")
    plan.add_argument("--seed", type=int, default=1)
    plan.add_argument("--output", type=Path, help="save solution JSON and a separate reroute log")

    bench = commands.add_parser("benchmark", help="compare methods on selected v2 cases")
    bench.add_argument("cases", nargs="*", help="case IDs (default: 12 selected cases)")
    bench.add_argument("--seeds", type=_positive, default=len(DEFAULT_SEEDS))
    bench.add_argument("--effort", type=_effort, default=1.0)

    full = commands.add_parser("suite", help="run all 1000 v2 cases at one seed")
    full.add_argument("--seed", type=int, default=1)
    full.add_argument("--effort", type=_effort, default=1.0)
    full.add_argument("--workers", type=_positive, default=min(8, os.cpu_count() or 1))
    full.add_argument("--limit", type=_positive, help="run the first N cases without saving")

    fleet = commands.add_parser("fleet", help="compare 2–5 vans on benchmark v2")
    fleet.add_argument("scenarios", nargs="*", help="manifest case IDs or v2 JSON files")
    fleet.add_argument("--algorithm", choices=ALGORITHMS, default="sa")
    fleet.add_argument("--seed", type=int, default=1)
    fleet.add_argument("--effort", type=_effort, default=1.0)
    return parser


def _plan(args: argparse.Namespace) -> None:
    scenario = _scenario(args.scenario)
    run = run_plan(scenario, args.algorithm, args.seed)
    print(f"## {scenario.name}: {ALGORITHMS[args.algorithm]}\n")
    print(report.run_report(run))
    if args.output:
        log_path = args.output.with_name(f"{args.output.stem}.reroutes.json")
        args.output.write_text(json.dumps(run.solution, indent=2) + "\n", encoding="utf-8")
        log_path.write_text(json.dumps({"reroutes": run.reroutes}, indent=2) + "\n", encoding="utf-8")
        print(f"\nSaved {args.output} and {log_path}")


def _benchmark(args: argparse.Namespace) -> None:
    parts = [
        "# Selected benchmark v2 cases",
        f"Effort {args.effort}. Seeds per solver: up to {args.seeds}. "
        "The reference Greedy uses the evaluator's routing.",
    ]
    for case_id in args.cases or SELECTED_CASES:
        scenario = _scenario(case_id)
        print(f"Running {scenario.id}...", flush=True)
        methods = run_benchmark(scenario, tuple(range(1, args.seeds + 1)), args.effort)
        parts += [
            f"## {scenario.id}",
            report.comparison([(ALGORITHMS[result.algorithm], result.runs) for result in methods]),
            "### Reference baselines",
            report.comparison([(name, (run_baseline(scenario, method),))
                               for method, name in BASELINES.items()]),
            report.run_report(min((result.best for result in methods), key=lambda run: run.totals.key)),
        ]
    # PB-20: A single selected case overwrites the shared report.
    _save("shared_selected.md", "\n\n".join(parts) + "\n")


def _suite(args: argparse.Namespace) -> None:
    case_ids = list(official.case_index())[:args.limit]

    def show(done: int, total: int) -> None:
        if done % 50 == 0 or done == total:
            print(f"{done} of {total} cases", flush=True)

    rows = suite.run_suite(case_ids, args.seed, args.effort, args.workers, show)
    summary = suite.summarise(rows, seed=args.seed, effort=args.effort, workers=args.workers)
    if args.limit:
        print(report.suite_report(summary))
    else:
        suite.save(rows, summary)
        _save("shared_all_cases.md", report.suite_report(summary))


def _fleet(args: argparse.Namespace) -> None:
    names = args.scenarios or [f"{level}_evening_s11" for level in ("easy", "medium", "hard")]
    for name in names:
        scenario = _scenario(name)
        results = compare_fleets(scenario, args.algorithm, (args.seed,), args.effort)
        print(f"## {scenario.id} · fleet comparison\n")
        print(report.fleet_report(results) + "\n")


def _serve(args: argparse.Namespace) -> None:
    import uvicorn

    print(f"Open http://127.0.0.1:{args.port}", flush=True)
    uvicorn.run("rebalancer.web.api:app", host="127.0.0.1", port=args.port, log_level="warning")


def main() -> None:
    args = _build_parser().parse_args()
    commands = {"serve": _serve, "plan": _plan, "benchmark": _benchmark, "suite": _suite, "fleet": _fleet}
    try:
        commands[args.command](args)
    except (ValueError, KeyError) as error:
        raise SystemExit(f"Invalid benchmark input: {error}") from error


if __name__ == "__main__":
    main()
