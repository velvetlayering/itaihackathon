"""Run algorithms on scenarios and compare fleet sizes.

Every plan that enters a result table is checked by the independent validator.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from statistics import mean, pstdev

from rebalancer.core.models import Plan, Scenario, VanSpec
from rebalancer.optimization.solver import ALGORITHMS, solve
from rebalancer.planning.problem import PlanningProblem, problem_from_scenario
from rebalancer.planning.validator import validate_plan
from rebalancer.simulation.engine import Simulation

DEFAULT_SEEDS = (1, 2, 3, 4, 5)


@dataclass
class AlgorithmResult:
    """Results of one algorithm on one scenario over several seeds."""

    scenario_id: str
    algorithm: str
    runs: int
    best_plan: Plan
    best_missing: int
    best_km: float
    best_makespan_min: float
    mean_missing: float
    mean_km: float
    std_km: float
    mean_makespan_min: float
    mean_runtime_s: float
    # Simulation of the best plan with the scripted road events.
    events_km: float
    events_makespan_min: float
    events_missing: int
    events_on_time: bool
    replans: int
    accepted_replans: int
    max_replan_s: float


@dataclass
class FleetResult:
    van_count: int
    missing: int
    km: float
    makespan_min: float
    used_vans: int
    plan: Plan


def missing_scooters(problem: PlanningProblem, plan: Plan) -> int:
    """Scooters that deficit zones still lack after the plan."""
    dropped = -sum(
        stop.delta for route in plan.routes for stop in route.stops if stop.delta < 0
    )
    return problem.total_deficit - dropped


def _checked_plan(
    problem: PlanningProblem, algorithm: str, seed: int, effort: float
) -> Plan:
    plan = solve(problem, algorithm, seed, effort)
    errors = validate_plan(problem, plan)
    if errors:
        raise RuntimeError(f"{algorithm} with seed {seed} made an invalid plan: {errors}")
    return plan


def _plan_key(problem: PlanningProblem, plan: Plan) -> tuple[int, float, float]:
    return (
        missing_scooters(problem, plan),
        round(plan.total_km, 3),
        round(plan.makespan_min, 3),
    )


def run_algorithm(
    scenario: Scenario,
    algorithm: str,
    seeds: tuple[int, ...] = DEFAULT_SEEDS,
    effort: float = 1.0,
) -> AlgorithmResult:
    problem = problem_from_scenario(scenario)
    if algorithm == "greedy":
        seeds = seeds[:1]  # Greedy has no randomness
    plans = [_checked_plan(problem, algorithm, seed, effort) for seed in seeds]
    best_index = min(range(len(plans)), key=lambda i: _plan_key(problem, plans[i]))
    best = plans[best_index]

    # The Greedy row shows Greedy alone, so its replans do not use SA or Tabu.
    simulation = Simulation(scenario, best, algorithm, seed=seeds[best_index])
    simulation.run_to_end()
    missing_after = -sum(
        amount for amount in simulation.remaining_imbalance.values() if amount < 0
    )
    kms = [plan.total_km for plan in plans]
    return AlgorithmResult(
        scenario_id=scenario.id,
        algorithm=algorithm,
        runs=len(plans),
        best_plan=best,
        best_missing=missing_scooters(problem, best),
        best_km=best.total_km,
        best_makespan_min=best.makespan_min,
        mean_missing=mean(missing_scooters(problem, plan) for plan in plans),
        mean_km=mean(kms),
        std_km=pstdev(kms),
        mean_makespan_min=mean(plan.makespan_min for plan in plans),
        mean_runtime_s=mean(plan.runtime_s for plan in plans),
        events_km=simulation.total_km,
        events_makespan_min=simulation.makespan_min,
        events_missing=missing_after,
        events_on_time=simulation.makespan_min <= scenario.horizon_min + 1e-6,
        replans=len(simulation.replans),
        accepted_replans=sum(result.accepted for result in simulation.replans),
        max_replan_s=max((result.runtime_s for result in simulation.replans), default=0.0),
    )


def run_benchmark(
    scenario: Scenario,
    seeds: tuple[int, ...] = DEFAULT_SEEDS,
    effort: float = 1.0,
) -> list[AlgorithmResult]:
    return [run_algorithm(scenario, algorithm, seeds, effort) for algorithm in ALGORITHMS]


def with_fleet(scenario: Scenario, van_count: int) -> Scenario:
    """The same task with another number of vans.

    Own vans of the scenario come first, then the other depots of the city. A
    smaller fleet is always a part of a larger one.
    """
    if van_count < 1:
        raise ValueError("A fleet needs at least one van")
    vans = list(scenario.vans[:van_count])
    used = {van.start for van in vans}
    free = [node for node in scenario.city.van_depots if node not in used]
    taken_ids = {van.id for van in vans}
    while len(vans) < van_count:
        start = free.pop(0) if free else scenario.vans[len(vans) % len(scenario.vans)].start
        number = len(vans) + 1
        while f"V{number}" in taken_ids:
            number += 1
        taken_ids.add(f"V{number}")
        vans.append(VanSpec(f"V{number}", start, scenario.vans[0].capacity))
    return replace(scenario, vans=vans)


def compare_fleets(
    scenario: Scenario,
    algorithm: str = "sa",
    sizes: tuple[int, ...] = (2, 3, 4, 5),
    seeds: tuple[int, ...] = (1, 2, 3),
    effort: float = 1.0,
) -> list[FleetResult]:
    """Best plan over the seeds for each fleet size, without road events.

    Each size is solved from scratch. An extra van can never make the true
    optimum worse, but a heuristic may still find a slightly longer plan.
    """
    results = []
    for size in sizes:
        problem = problem_from_scenario(with_fleet(scenario, size))
        plans = [_checked_plan(problem, algorithm, seed, effort) for seed in seeds]
        best = min(plans, key=lambda plan: _plan_key(problem, plan))
        results.append(
            FleetResult(
                van_count=size,
                missing=missing_scooters(problem, best),
                km=best.total_km,
                makespan_min=best.makespan_min,
                used_vans=sum(bool(route.legs) for route in best.routes),
                plan=best,
            )
        )
    return results
