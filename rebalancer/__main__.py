"""Command line: python -m rebalancer {serve,plan,benchmark,fleet}"""

from __future__ import annotations

import argparse
from pathlib import Path

from rebalancer.benchmarks import report
from rebalancer.benchmarks.runner import (
    DEFAULT_SEEDS,
    compare_fleets,
    run_benchmark,
)
from rebalancer.benchmarks.scenario_io import load_all, load_scenario
from rebalancer.core.models import Scenario
from rebalancer.optimization.solver import ALGORITHMS, solve
from rebalancer.planning.problem import problem_from_scenario
from rebalancer.planning.validator import validate_plan

RESULTS_DIR = Path(__file__).parent.parent / "docs" / "results"


def _scenarios(name: str) -> list[Scenario]:
    known = load_all()
    if name == "all":
        return list(known.values())
    if name in known:
        return [known[name]]
    if Path(name).is_file():
        return [load_scenario(name)]
    raise SystemExit(f"Unknown scenario '{name}'. Use all, a JSON file or: {', '.join(known)}")


def _save(filename: str, text: str) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    path = RESULTS_DIR / filename
    path.write_text(text, encoding="utf-8")
    print(f"Saved {path}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m rebalancer")
    commands = parser.add_subparsers(dest="command", required=True)

    serve = commands.add_parser("serve", help="start the web interface")
    serve.add_argument("--port", type=int, default=8000)

    plan_cmd = commands.add_parser("plan", help="print the plan for one scenario")
    plan_cmd.add_argument("scenario", help="easy, medium, hard or a JSON file")
    plan_cmd.add_argument("--algorithm", choices=list(ALGORITHMS), default="sa")
    plan_cmd.add_argument("--seed", type=int, default=1)

    bench = commands.add_parser("benchmark", help="compare the algorithms")
    bench.add_argument("scenario", nargs="?", default="all")
    bench.add_argument("--seeds", type=int, default=len(DEFAULT_SEEDS), help="runs per algorithm")

    fleet = commands.add_parser("fleet", help="compare 2-5 vans")
    fleet.add_argument("scenario", nargs="?", default="all")
    fleet.add_argument("--algorithm", choices=list(ALGORITHMS), default="sa")

    args = parser.parse_args()
    if args.command == "serve":
        import uvicorn

        print(f"Open http://127.0.0.1:{args.port}")
        uvicorn.run(
            "rebalancer.web.api:app", host="127.0.0.1", port=args.port, log_level="warning"
        )
    elif args.command == "plan":
        for scenario in _scenarios(args.scenario):
            problem = problem_from_scenario(scenario)
            plan = solve(problem, args.algorithm, args.seed)
            errors = validate_plan(problem, plan)
            print(f"## {scenario.name}: {ALGORITHMS[args.algorithm]}\n")
            print(f"Total distance: {plan.total_km:.1f} km")
            print(f"Max van time: {plan.makespan_min:.1f} min")
            print(f"Validator: {'OK' if not errors else errors}\n")
            print(report.unserved_text(scenario, plan) + "\n")
            print(report.allocation_table(scenario, plan) + "\n")
            print(report.route_sheets(scenario, plan))
    elif args.command == "benchmark":
        if args.seeds < 1:
            parser.error("--seeds must be at least 1")
        parts = ["# Benchmark results\n", "Created with `python -m rebalancer benchmark`.\n"]
        for scenario in _scenarios(args.scenario):
            print(f"Running {scenario.id}...")
            results = run_benchmark(scenario, tuple(range(1, args.seeds + 1)))
            parts.append(report.benchmark_report(scenario, results))
        _save("benchmark.md", "\n".join(parts))
    elif args.command == "fleet":
        parts = [
            "# Fleet size comparison\n",
            f"Algorithm: {ALGORITHMS[args.algorithm]}, best of 3 runs per size, no road "
            "events. Created with `python -m rebalancer fleet`.\n",
        ]
        for scenario in _scenarios(args.scenario):
            print(f"Running {scenario.id}...")
            results = compare_fleets(scenario, args.algorithm)
            parts.append(report.fleet_report(scenario, results))
        _save("fleet.md", "\n".join(parts))


if __name__ == "__main__":
    main()
