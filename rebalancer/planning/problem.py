"""The planning problem solved by Greedy, SA, Tabu and the replanner.

A first plan and a replan in the middle of the work are the same problem. Only
the van states (position, load, ready time) and the remaining imbalance differ.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from rebalancer.city.pathfinding import PathFinder
from rebalancer.city.traffic import RoadConditions
from rebalancer.core.models import Scenario, ScoreWeights, Stop, VanState


@dataclass
class PlanningProblem:
    imbalance: dict[str, int]  # above 0: pick up, below 0: drop off
    vans: list[VanState]
    horizon_min: float  # minutes left until the deadline
    service_min: float
    paths: PathFinder
    # Optional rules, used by the shared benchmark
    service_per_scooter_min: float = 0.0
    depot: str | None = None
    collect: dict[str, int] = field(default_factory=dict)
    weights: ScoreWeights = ScoreWeights()
    # (from, to) -> (km, minutes). Unreachable pairs are absent.
    legs: dict[tuple[str, str], tuple[float, float]] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.imbalance = {z: d for z, d in self.imbalance.items() if d != 0}
        for van in self.vans:
            if min(van.load, van.low) < 0 or van.load + van.low > van.capacity:
                raise ValueError(f"Van {van.id} has an impossible load")
        self.collect = {z: amount for z, amount in self.collect.items() if amount > 0}
        if self.collect and self.depot is None:
            raise ValueError("Collecting low-battery scooters needs a depot")
        places = set(self.imbalance) | set(self.collect) | {van.node for van in self.vans}
        if self.depot is not None:
            places.add(self.depot)
        nodes = sorted(places)
        self.legs = {}
        for a in nodes:
            for b in nodes:
                path = self.paths.find(a, b)
                if path is not None:
                    self.legs[a, b] = (path.km, path.minutes)

    @property
    def total_deficit(self) -> int:
        return -sum(d for d in self.imbalance.values() if d < 0)

    @property
    def total_collect(self) -> int:
        return sum(self.collect.values())

    def time_limit(self, van: VanState) -> float:
        return min(self.horizon_min, van.limit_min)

    def stop_minutes(self, stop: Stop) -> float:
        return stop_minutes(
            stop, self.depot, self.service_min, self.service_per_scooter_min
        )

    def reachable(self, a: str, b: str) -> bool:
        return (a, b) in self.legs


def stop_minutes(
    stop: Stop, depot: str | None, per_stop: float, per_scooter: float
) -> float:
    """Service time. The depot has no fixed part, only the unloading."""
    fixed = 0.0 if stop.zone == depot else per_stop
    return fixed + stop.handled * per_scooter


def problem_from_scenario(scenario: Scenario) -> PlanningProblem:
    conditions = RoadConditions(scenario.slot, set(scenario.closed_roads))
    return PlanningProblem(
        imbalance=scenario.imbalance,
        vans=[
            VanState(
                van.id,
                van.start,
                van.capacity,
                max_km=van.max_km,
                limit_min=van.shift_min,
            )
            for van in scenario.vans
        ],
        horizon_min=scenario.horizon_min,
        service_min=scenario.service_min,
        paths=PathFinder(scenario.city, conditions),
        service_per_scooter_min=scenario.service_per_scooter_min,
        depot=scenario.depot,
        collect=dict(scenario.collect),
        weights=scenario.weights,
    )
