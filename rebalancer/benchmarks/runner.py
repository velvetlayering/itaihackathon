"""Run algorithms on one scenario and compare fleet sizes.

Every plan in a result table passes our independent validator. Plans for the
shared benchmark must also pass its official `evaluate`, and both must agree.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from statistics import mean, pstdev
from time import perf_counter

from rebalancer.benchmarks import official
from rebalancer.core.models import Plan, Scenario, VanRoute
from rebalancer.optimization.solver import ALGORITHMS, solve
from rebalancer.planning.problem import PlanningProblem, problem_from_scenario
from rebalancer.planning.validator import validate_plan
from rebalancer.simulation.engine import Simulation

DEFAULT_SEEDS = (1, 2, 3, 4, 5)
BASELINES = {"no_op": "Do nothing (benchmark)", "greedy": "Greedy (benchmark)"}


@dataclass(frozen=True)
class PlanTotals:
    """`score` is missing x M + uncollected x C + km, with the scenario weights.
    For the shared benchmark it equals the official score."""

    score: float
    missing: int
    uncollected: int
    km: float
    makespan_min: float

    @property
    def key(self) -> tuple[float, float]:
        return (round(self.score, 3), round(self.makespan_min, 3))


@dataclass
class EventResult:
    """Simulation of the best plan with the scripted road events."""

    km: float
    makespan_min: float
    missing: int
    on_time: bool
    replans: int
    accepted_replans: int
    max_replan_s: float


@dataclass
class AlgorithmResult:
    """Results of one algorithm on one scenario over several seeds."""

    algorithm: str
    runs: int
    best_plan: Plan
    best: PlanTotals
    mean_score: float
    std_score: float
    mean_km: float
    std_km: float
    mean_missing: float
    mean_uncollected: float
    mean_makespan_min: float
    mean_runtime_s: float
    events: EventResult | None


@dataclass
class FleetResult:
    van_count: int
    used_vans: int
    totals: PlanTotals
    plan: Plan


def plan_totals(problem: PlanningProblem, plan: Plan) -> PlanTotals:
    dropped = collected = 0
    for route in plan.routes:
        for stop in route.stops:
            if stop.zone != problem.depot:
                dropped -= min(0, stop.delta)
                collected += stop.collect
    missing = problem.total_deficit - dropped
    uncollected = problem.total_collect - collected
    weights = problem.weights
    score = weights.missing * missing + weights.uncollected * uncollected + plan.total_km
    return PlanTotals(score, missing, uncollected, plan.total_km, plan.makespan_min)


def checked_totals(scenario: Scenario, problem: PlanningProblem, plan: Plan) -> PlanTotals:
    """Check a plan in two independent ways and return its totals."""
    errors = validate_plan(problem, plan)
    if errors:
        raise RuntimeError(f"Invalid plan for {scenario.id}: {errors[:3]}")
    totals = plan_totals(problem, plan)
    if scenario.official_case is not None:
        result = official.evaluate(scenario, plan)  # raises on any broken rule
        longest = max((route["minutes"] for route in result["routes"]), default=0.0)
        ours = (totals.score, totals.missing, totals.uncollected, totals.km,
                totals.makespan_min)
        theirs = (result["score"], result["unmet_target"], result["uncollected"],
                  result["distance_km"], longest)
        if any(abs(a - b) > 1e-6 for a, b in zip(ours, theirs)):
            raise RuntimeError(f"{scenario.id}: our totals {ours} differ from {theirs}")
    return totals


def baseline_totals(scenario: Scenario, method: str) -> tuple[PlanTotals, float]:
    """Official result and runtime of a method that comes with the benchmark."""
    if scenario.official_case is None:
        raise ValueError("Baselines exist only for the shared benchmark")
    started = perf_counter()
    result = official.baseline(scenario.official_case, method)
    runtime = perf_counter() - started
    longest = max((route["minutes"] for route in result["routes"]), default=0.0)
    totals = PlanTotals(
        result["score"],
        result["unmet_target"],
        result["uncollected"],
        result["distance_km"],
        longest,
    )
    return totals, runtime


def run_algorithm(
    scenario: Scenario,
    algorithm: str,
    seeds: tuple[int, ...] = DEFAULT_SEEDS,
    effort: float = 1.0,
) -> AlgorithmResult:
    problem = problem_from_scenario(scenario)
    if algorithm == "greedy":
        seeds = seeds[:1]  # Greedy has no randomness
    plans = [solve(problem, algorithm, seed, effort) for seed in seeds]
    totals = [checked_totals(scenario, problem, plan) for plan in plans]
    best = min(range(len(plans)), key=lambda i: totals[i].key)

    events = None
    if scenario.events:
        events = _simulate_events(scenario, plans[best], algorithm, seeds[best])
    scores, kms = [t.score for t in totals], [t.km for t in totals]
    return AlgorithmResult(
        algorithm=algorithm,
        runs=len(plans),
        best_plan=plans[best],
        best=totals[best],
        mean_score=mean(scores),
        std_score=pstdev(scores),
        mean_km=mean(kms),
        std_km=pstdev(kms),
        mean_missing=mean(t.missing for t in totals),
        mean_uncollected=mean(t.uncollected for t in totals),
        mean_makespan_min=mean(t.makespan_min for t in totals),
        mean_runtime_s=mean(plan.runtime_s for plan in plans),
        events=events,
    )


def _simulate_events(
    scenario: Scenario, plan: Plan, algorithm: str, seed: int
) -> EventResult:
    # The Greedy row shows Greedy alone, so its replans do not use SA or Tabu.
    simulation = Simulation(scenario, plan, algorithm, seed)
    simulation.run_to_end()
    replans = simulation.replans
    return EventResult(
        km=simulation.total_km,
        makespan_min=simulation.makespan_min,
        missing=simulation.projection().missing,
        on_time=simulation.makespan_min <= scenario.horizon_min + 1e-6,
        replans=len(replans),
        accepted_replans=sum(result.accepted for result in replans),
        max_replan_s=max((result.runtime_s for result in replans), default=0.0),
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
    if van_count < 1 or not scenario.vans:
        raise ValueError("A fleet needs at least one van")
    template = scenario.vans[0]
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
        vans.append(replace(template, id=f"V{number}", start=start))
    return replace(scenario, vans=vans)


def compare_fleets(
    scenario: Scenario,
    algorithm: str = "sa",
    sizes: tuple[int, ...] = (2, 3, 4, 5),
    seeds: tuple[int, ...] = (1, 2, 3),
    effort: float = 1.0,
) -> list[FleetResult]:
    """Best plan over the seeds for each fleet size, without road events.

    A smaller fleet is part of a larger one, and extra vans may stay idle. So the
    best plan of the previous size is also a candidate for the next one. Without
    it, the randomness of the search could make a larger fleet look worse.
    """
    results: list[FleetResult] = []
    for size in sorted(sizes):
        fleet = with_fleet(scenario, size)
        if fleet.official_case is not None:
            # The official evaluator must know the changed fleet as well.
            fleet = replace(fleet, official_case=_official_case_for(fleet))
        problem = problem_from_scenario(fleet)
        plans = [solve(problem, algorithm, seed, effort) for seed in seeds]
        if results:
            smaller = results[-1].plan
            idle = [
                VanRoute(van.id, van.start, [], 0.0, 0.0)
                for van in fleet.vans[len(smaller.routes):]
            ]
            plans.append(replace(smaller, routes=[*smaller.routes, *idle]))
        totals = [checked_totals(fleet, problem, plan) for plan in plans]
        best = min(range(len(plans)), key=lambda i: totals[i].key)
        results.append(
            FleetResult(
                van_count=size,
                used_vans=sum(bool(route.legs) for route in plans[best].routes),
                totals=totals[best],
                plan=plans[best],
            )
        )
    return results


def _official_case_for(fleet: Scenario) -> dict:
    trucks = [
        {
            "id": van.id,
            "capacity": van.capacity,
            "shift_minutes": van.shift_min,
            "max_distance_km": van.max_km,
        }
        for van in fleet.vans
    ]
    return {**fleet.official_case, "trucks": trucks}
