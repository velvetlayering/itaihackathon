"""Plan, simulate and replay benchmark v2 solutions with the official evaluator."""

from __future__ import annotations

from dataclasses import dataclass, replace
from math import isclose
from time import perf_counter
from typing import Any

from rebalancer.benchmarks import official
from rebalancer.core.models import Scenario, VanSpec
from rebalancer.optimization.solver import ALGORITHMS, solve
from rebalancer.planning.problem import PlanningProblem, problem_from_scenario
from rebalancer.planning.validator import validate_plan
from rebalancer.simulation.engine import Simulation

DEFAULT_SEEDS = (1, 2, 3, 4, 5)
BASELINES = {"no_op": "Do nothing (benchmark)", "greedy": "Greedy (evaluator routing)"}


@dataclass(frozen=True)
class RunTotals:
    complete: bool
    missing: int
    km: float
    makespan_min: float
    reroutes: int

    @property
    def key(self) -> tuple[bool, int, float, float]:
        # PB-19: The planner rounds distance to metres, so the two rankings can differ.
        return (not self.complete, self.missing, round(self.km, 6), round(self.makespan_min, 6))


@dataclass(frozen=True)
class Run:
    solution: dict[str, Any]
    evaluation: dict[str, Any]
    reroutes: list[dict[str, Any]]
    runtime_s: float
    # The v2 solution format can only end a leg at a station.
    unexported_km: float = 0.0

    @property
    def totals(self) -> RunTotals:
        return RunTotals(
            self.evaluation["complete"],
            self.evaluation["unmet_target"],
            self.evaluation["distance_km"],
            self.evaluation["makespan_minutes"],
            len(self.reroutes),
        )


@dataclass(frozen=True)
class AlgorithmResult:
    algorithm: str
    runs: tuple[Run, ...]

    @property
    def best(self) -> Run:
        return min(self.runs, key=lambda run: run.totals.key)


@dataclass(frozen=True)
class FleetResult:
    van_count: int
    run: Run

    @property
    def used_vans(self) -> int:
        return sum(bool(route["stops"]) for route in self.run.solution["routes"])


def run_plan(
    scenario: Scenario, algorithm: str, seed: int = 1, effort: float = 1.0,
    *, problem: PlanningProblem | None = None,
) -> Run:
    # PB-12: Batch runs supply a prebuilt problem, so their times omit path preparation.
    started = perf_counter()
    if problem is None:
        problem = problem_from_scenario(scenario)
    plan = solve(problem, algorithm, seed, effort)
    if errors := validate_plan(problem, plan):
        raise RuntimeError(f"Invalid plan for {scenario.id}: {errors[:3]}")
    # PB-13: The simulation uses its own replanning budget independently of effort.
    simulation = Simulation(scenario, plan, algorithm, seed)
    simulation.run_to_end()
    solution = official.solution_from_simulation(simulation)
    result = official.evaluate(scenario, solution)
    unexported_km = _check_replay(simulation, result)
    return Run(solution, result, simulation.reroutes, perf_counter() - started, unexported_km)


def _check_replay(simulation: Simulation, result: dict[str, Any]) -> float:
    """Verify every driven route, accounting for tails that v2 cannot encode."""
    stations = simulation.scenario.station_ids
    replayed = {route["truck_id"]: route for route in result["routes"]}
    stock = {station: simulation.inventory[node] for node, station in stations.items()}
    # PB-10: Matching totals do not establish that the exported trace matches the drive.
    if stock != result["final_stock"]:
        raise RuntimeError(f"{simulation.scenario.id}: replayed station stocks differ")
    unexported_km = 0.0
    for van in simulation.vans:
        route = replayed[van.id]
        tail = [simulation.city.roads[edge_id] for edge_id in van.trace_roads] if van.node not in stations else []
        extra_km = sum(road.km for road in tail)
        extra_min = sum(simulation.conditions.travel_minutes(road) for road in tail)
        if (
            route["load"] != van.load
            or not isclose(van.km, route["distance_km"] + extra_km, rel_tol=0, abs_tol=1e-6)
            or not isclose(van.finish_min, route["minutes"] + extra_min, rel_tol=0, abs_tol=1e-6)
        ):
            raise RuntimeError(f"{simulation.scenario.id}: replayed route differs for {van.id}")
        unexported_km += extra_km
    # PB-18: The unexported driving time is checked and then discarded.
    return unexported_km


def run_baseline(scenario: Scenario, method: str) -> Run:
    started = perf_counter()
    solution = official.baseline_solution(scenario.official_case, method)
    # PB-03: The reference Greedy can exceed the deadline and abort the batch.
    evaluation = official.evaluate(scenario, solution)
    # PB-17: The evaluator counts blocked legs, while planner logs include reassignment.
    reroutes = [
        {"truck_id": route["truck_id"], **entry}
        for route in evaluation["routes"] for entry in route["reroutes"]
    ]
    return Run(solution, evaluation, reroutes, perf_counter() - started)


def run_benchmark(
    scenario: Scenario, seeds: tuple[int, ...] = DEFAULT_SEEDS, effort: float = 1.0,
) -> list[AlgorithmResult]:
    problem = problem_from_scenario(scenario)
    return [
        AlgorithmResult(algorithm, tuple(
            run_plan(scenario, algorithm, seed, effort, problem=problem)
            for seed in (seeds[:1] if algorithm == "greedy" else seeds)
        ))
        for algorithm in ALGORITHMS
    ]


def with_fleet(scenario: Scenario, size: int) -> Scenario:
    """Extend the case fleet using its own start nodes. Keep the existing vans."""
    if scenario.official_case is None or size not in range(2, 6):
        raise ValueError("Fleet comparison requires a benchmark v2 case and 2–5 vans")
    vans = list(scenario.vans[:size])
    taken = {van.id for van in scenario.vans}
    next_id = len(scenario.vans)
    while len(vans) < size:
        while f"v{next_id}" in taken:
            next_id += 1
        start = scenario.vans[len(vans) % len(scenario.vans)].start
        vans.append(VanSpec(f"v{next_id}", start))
        next_id += 1
    trucks = [
        {"id": van.id, "start_node_id": van.start, "capacity": van.capacity, "initial_load": 0}
        for van in vans
    ]
    return replace(scenario, vans=vans, official_case={**scenario.official_case, "trucks": trucks})


def compare_fleets(
    scenario: Scenario, algorithm: str = "sa", seeds: tuple[int, ...] = (1, 2, 3),
    effort: float = 1.0,
) -> list[FleetResult]:
    """Compare fleets on the same roads, closures and deadline."""
    results: list[FleetResult] = []
    for size in range(2, 6):
        fleet = with_fleet(scenario, size)
        problem = problem_from_scenario(fleet)
        runs = [
            run_plan(fleet, algorithm, seed, effort, problem=problem)
            for seed in (seeds[:1] if algorithm == "greedy" else seeds)
        ]
        if results:
            # The larger fleet can replay the previous solution with its extra vans idle.
            # PB-16: The report cannot distinguish a carried-over winner from a new fleet run.
            previous = results[-1].run
            runs.append(replace(previous, evaluation=official.evaluate(fleet, previous.solution)))
        results.append(FleetResult(size, min(runs, key=lambda run: run.totals.key)))
    return results
