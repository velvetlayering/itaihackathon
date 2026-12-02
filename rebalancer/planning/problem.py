"""The planning problem solved by Greedy, SA, Tabu and the replanner.

A first plan and a replan in the middle of the work are the same problem. Only
the van states (position, load, ready time) and the remaining imbalance differ.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from rebalancer.city.pathfinding import PathFinder
from rebalancer.city.traffic import RoadConditions
from rebalancer.core.models import Scenario, VanState


@dataclass
class PlanningProblem:
    imbalance: dict[str, int]  # above 0: pick up, below 0: drop off
    vans: list[VanState]
    horizon_min: float  # minutes left until the deadline
    service_min: float
    paths: PathFinder
    # (from, to) -> (km, minutes). Unreachable pairs are absent.
    legs: dict[tuple[str, str], tuple[float, float]] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.imbalance = {z: d for z, d in self.imbalance.items() if d != 0}
        for van in self.vans:
            if not 0 <= van.load <= van.capacity:
                raise ValueError(f"Van {van.id} has an impossible load of {van.load}")
        nodes = sorted(set(self.imbalance) | {van.node for van in self.vans})
        self.legs = {}
        for a in nodes:
            for b in nodes:
                path = self.paths.find(a, b)
                if path is not None:
                    self.legs[a, b] = (path.km, path.minutes)

    @property
    def total_deficit(self) -> int:
        return -sum(d for d in self.imbalance.values() if d < 0)

    def reachable(self, a: str, b: str) -> bool:
        return (a, b) in self.legs


def problem_from_scenario(scenario: Scenario) -> PlanningProblem:
    conditions = RoadConditions(scenario.slot, set(scenario.closed_roads))
    return PlanningProblem(
        imbalance=scenario.imbalance,
        vans=[VanState(van.id, van.start, van.capacity) for van in scenario.vans],
        horizon_min=scenario.horizon_min,
        service_min=scenario.service_min,
        paths=PathFinder(scenario.city, conditions),
    )
