"""Small scenarios and an exact solver used only by the tests."""

from __future__ import annotations

import heapq
from itertools import count
from random import Random

from rebalancer.benchmarks.scenario_io import load_case
from rebalancer.core.models import Scenario, Slot, VanSpec
from rebalancer.planning.problem import PlanningProblem


def make_scenario(
    imbalance: dict[str, int],
    vans: list[str] | None = None,
    horizon: float = 600,
    slot: Slot = Slot.NIGHT,
    **extra,
) -> Scenario:
    return Scenario(
        id="test",
        name="Test",
        city=load_case("medium_daytime_s11").city,
        slot=slot,
        start_min=0,
        deadline_min=horizon,
        current={zone: 20 + max(amount, 0) for zone, amount in imbalance.items()},
        target={zone: 20 + max(-amount, 0) for zone, amount in imbalance.items()},
        vans=[VanSpec(f"V{i + 1}", node) for i, node in enumerate(vans or ["n000"])],
        service_min=0,
        **extra,
    )


def random_scenario(
    seed: int, zones: int = 12, scooters: int = 30, vans: int = 3, horizon: float = 600
) -> Scenario:
    rng = Random(seed)
    city = load_case("medium_daytime_s11").city
    chosen = rng.sample(city.zones, zones)
    imbalance = dict.fromkeys(chosen, 0)
    for _ in range(scooters):
        imbalance[rng.choice(chosen[: zones // 2])] += 1
        imbalance[rng.choice(chosen[zones // 2 :])] -= 1
    return make_scenario(imbalance, city.van_depots[:vans], horizon)


def optimal_km(problem: PlanningProblem) -> float:
    """Exact optimum for ONE van without a tight deadline.

    Uniform-cost search over (position, load, remaining imbalance). Every
    feasible quantity is tried, so this works only for very small tasks.
    """
    van = problem.vans[0]
    zones = tuple(sorted(problem.imbalance))
    start = (van.node, van.load, tuple(problem.imbalance[z] for z in zones))
    tie, best, done = count(), {start: 0.0}, set()
    heap = [(0.0, next(tie), start)]
    while heap:
        km, _, state = heapq.heappop(heap)
        if state in done:
            continue
        done.add(state)
        node, load, left = state
        if not any(left):
            return km
        for index, zone in enumerate(zones):
            amount = left[index]
            if not amount or (node, zone) not in problem.legs:
                continue
            room = van.capacity - load if amount > 0 else load
            for qty in range(1, min(abs(amount), room) + 1):
                delta = qty if amount > 0 else -qty
                after = left[:index] + (amount - delta,) + left[index + 1 :]
                new_state = (zone, load + delta, after)
                cost = km + problem.legs[node, zone][0]
                if cost < best.get(new_state, float("inf")):
                    best[new_state] = cost
                    heapq.heappush(heap, (cost, next(tie), new_state))
    raise ValueError("No solution")
