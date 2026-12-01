"""Command line: python -m rebalancer {serve,plan,benchmark,suite,demo,fleet}"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from rebalancer.benchmarks import official, report, suite
from rebalancer.benchmarks.runner import (
    DEFAULT_SEEDS,
    checked_totals,
    compare_fleets,
    run_benchmark,
)
from rebalancer.benchmarks.scenario_io import load_case, load_demos, load_scenario
from rebalancer.core.models import Scenario
from rebalancer.optimization.solver import ALGORITHMS, solve
from rebalancer.planning.problem import problem_from_scenario

# One case per level and period. The seed is the first one in the benchmark.
SELECTED_CASES = [
    f"{level}_{period}_s11"
    for level in ("easy", "medium", "hard")
    for period in ("morning", "daytime", "evening", "night")
]
# Full route sheets only for these, otherwise the report would be too long.
CASES_WITH_ROUTES = ("easy_morning_s11", "easy_night_s11", "medium_daytime_s11",
                     "hard_evening_s11")


def _scenario(name: str) -> Scenario:
    if name in official.case_index():
        return load_case(name)
    demos = load_demos()
    if name in demos:
        return demos[name]
    if Path(name).is_file():
        return load_scenario(name)
    raise SystemExit(
        f"Unknown scenario '{name}'. Use a case id such as easy_morning_s11, a JSON "
        f"file or one of: {', '.join(demos)}"
    )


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


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m rebalancer")
    commands = parser.add_subparsers(dest="command", required=True)

    serve = commands.add_parser("serve", help="start the web interface")
    serve.add_argument("--port", type=int, default=8000)

    plan = commands.add_parser("plan", help="print the plan for one scenario")
    plan.add_argument("scenario", help="case id, demo id or JSON file")
    plan.add_argument("--algorithm", choices=list(ALGORITHMS), default="sa")
    plan.add_argument("--seed", type=int, default=1)
    plan.add_argument("--output", type=Path, help="save in the shared solution format")

    bench = commands.add_parser("benchmark", help="12 shared cases, several seeds")
    bench.add_argument("cases", nargs="*", help="case ids (default: 12 selected cases)")
    bench.add_argument("--seeds", type=_positive, default=len(DEFAULT_SEEDS))

    full = commands.add_parser("suite", help="all 1000 shared cases, one seed")
    full.add_argument("--seed", type=int, default=1)
    full.add_argument("--effort", type=float, default=1.0, help="share of the iterations")
    full.add_argument("--workers", type=_positive, default=max(1, (os.cpu_count() or 2) - 2))
    full.add_argument("--limit", type=_positive, help="first N cases only, nothing is saved")

    demo = commands.add_parser("demo", help="Miami demos with traffic and closures")
    demo.add_argument("--seeds", type=_positive, default=len(DEFAULT_SEEDS))

    fleet = commands.add_parser("fleet", help="compare 2-5 vans")
    fleet.add_argument("scenarios", nargs="*", help="default: 3 shared cases and the demos")
    fleet.add_argument("--algorithm", choices=list(ALGORITHMS), default="sa")
    return parser


def _plan(args: argparse.Namespace) -> None:
    scenario = _scenario(args.scenario)
    problem = problem_from_scenario(scenario)
    plan = solve(problem, args.algorithm, args.seed)
    totals = checked_totals(scenario, problem, plan)
    print(f"## {scenario.name}: {ALGORITHMS[args.algorithm]}\n")
    print(f"Metric 1, max van time: {totals.makespan_min:.1f} min")
    print(f"Metric 2, total distance: {totals.km:.1f} km")
    print(f"Missing scooters: {totals.missing}, not collected: {totals.uncollected}")
    if scenario.official_case is not None:
        print(f"Official score: {totals.score:.3f}")
    print("Validation: OK\n")
    print(report.unserved_text(scenario, plan) + "\n")
    print(report.allocation_table(scenario, plan) + "\n")
    print(report.route_sheets(scenario, plan))
    if args.output:
        if scenario.official_case is None:
            raise SystemExit("--output works only for cases of the shared benchmark")
        text = json.dumps(official.to_solution(scenario, plan), indent=2)
        args.output.write_text(text + "\n", encoding="utf-8")
        print(f"Saved {args.output}")


def _benchmark(args: argparse.Namespace) -> None:
    parts = [
        "# Shared benchmark, selected cases\n",
        f"{args.seeds} seeds per algorithm. Scores come from the official `evaluate` "
        "function, and lower is better. Score = 100 x unmet target + 50 x uncollected + km. "
        "Created with `python -m rebalancer benchmark`.\n",
    ]
    for case_id in args.cases or SELECTED_CASES:
        scenario = _scenario(case_id)
        print(f"Running {scenario.id}...", flush=True)
        results = run_benchmark(scenario, tuple(range(1, args.seeds + 1)))
        with_routes = bool(args.cases) or case_id in CASES_WITH_ROUTES
        parts.append(report.benchmark_report(scenario, results, with_routes))
    _save("shared_selected.md", "\n".join(parts))


def _suite(args: argparse.Namespace) -> None:
    case_ids = list(official.case_index())[: args.limit]

    def show(done: int, total: int) -> None:
        if done % 50 == 0 or done == total:
            print(f"{done} of {total} cases", flush=True)

    rows = suite.run_suite(case_ids, args.seed, args.effort, args.workers, show)
    summary = suite.summarise(
        rows, seed=args.seed, effort=args.effort, workers=args.workers
    )
    if args.limit:
        print(report.suite_report(summary))
        return
    suite.save(rows, summary)
    _save("shared_all_cases.md", report.suite_report(summary))


def _demo(args: argparse.Namespace) -> None:
    parts = [
        "# Miami demo results\n",
        "These scenarios are ours and are not part of the shared benchmark. They show road "
        "traffic, scripted closures and replanning. "
        "Created with `python -m rebalancer demo`.\n",
    ]
    for scenario in load_demos().values():
        print(f"Running {scenario.id}...", flush=True)
        results = run_benchmark(scenario, tuple(range(1, args.seeds + 1)))
        parts.append(report.benchmark_report(scenario, results))
    _save("miami_demo.md", "\n".join(parts))


def _fleet(args: argparse.Namespace) -> None:
    names = args.scenarios or [
        "easy_evening_s11", "medium_evening_s11", "hard_evening_s11", *load_demos(),
    ]
    parts = [
        "# Fleet size comparison\n",
        f"Algorithm: {ALGORITHMS[args.algorithm]}, best of 3 runs per size and the best plan of the smaller fleet (extra vans may stay "
        "idle), no road events. "
        "For shared cases, changing the fleet is our extension, so these scores are not "
        "comparable with other teams. Created with `python -m rebalancer fleet`.\n",
    ]
    for name in names:
        scenario = _scenario(name)
        print(f"Running {scenario.id}...", flush=True)
        parts.append(report.fleet_report(scenario, compare_fleets(scenario, args.algorithm)))
    _save("fleet.md", "\n".join(parts))


def main() -> None:
    args = _build_parser().parse_args()
    if args.command == "serve":
        import uvicorn

        print(f"Open http://127.0.0.1:{args.port}", flush=True)
        uvicorn.run(
            "rebalancer.web.api:app", host="127.0.0.1", port=args.port, log_level="warning"
        )
        return
    commands = {
        "plan": _plan,
        "benchmark": _benchmark,
        "suite": _suite,
        "demo": _demo,
        "fleet": _fleet,
    }
    commands[args.command](args)


if __name__ == "__main__":
    main()
