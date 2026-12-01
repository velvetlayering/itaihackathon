"""One full working day: trips, imbalance, rebalancing, then the next slot.

The same trip requests are also replayed without rebalancing. The difference in
lost trips shows what the vans achieve.
"""

from __future__ import annotations

from dataclasses import dataclass

from rebalancer.core.models import (
    SLOT_HOURS,
    SLOT_ORDER,
    City,
    Plan,
    Scenario,
    Slot,
    VanSpec,
    next_slot,
    straight_line_km,
)
from rebalancer.optimization.solver import solve
from rebalancer.planning.problem import problem_from_scenario
from rebalancer.simulation.demand import (
    apply_trips,
    draw_trips,
    rebalancing_window,
    target_inventory,
)
from rebalancer.simulation.engine import Simulation


@dataclass
class SlotReport:
    slot: Slot
    trips: int
    lost_with_rebalancing: int
    lost_without_rebalancing: int
    imbalance_before: int  # sum of absolute differences from the target
    imbalance_after: int
    planned_km: float
    actual_km: float
    makespan_min: float
    accidents: int
    scenario: Scenario
    plan: Plan


def run_day(
    city: City,
    total_scooters: int = 180,
    van_count: int = 3,
    algorithm: str = "sa",
    seed: int = 1,
    random_accidents: bool = True,
    effort: float = 0.3,
) -> list[SlotReport]:
    inventory = target_inventory(city, Slot.MORNING, total_scooters)
    untouched = dict(inventory)  # the same day without any vans
    vans = [VanSpec(f"V{i + 1}", node) for i, node in enumerate(city.van_depots[:van_count])]
    reports = []

    for slot in SLOT_ORDER:
        start, deadline = rebalancing_window(slot)
        trips = draw_trips(city, slot, SLOT_HOURS[slot][0], start, seed)
        inventory, lost = apply_trips(inventory, trips)
        untouched, lost_untouched = apply_trips(untouched, trips)

        scenario = Scenario(
            id=f"day-{slot.value}",
            name=f"Full day, {slot.value} rebalancing",
            city=city,
            slot=slot,
            start_min=start,
            deadline_min=deadline,
            current=dict(inventory),
            target=target_inventory(city, next_slot(slot), total_scooters),
            vans=list(vans),
            description=f"State after the {slot.value} trips of the full-day simulation.",
        )
        before = sum(abs(amount) for amount in scenario.imbalance.values())
        plan = solve(problem_from_scenario(scenario), algorithm, seed, effort)
        simulation = Simulation(
            scenario, plan, algorithm, seed, random_accidents, replan_effort=effort / 2
        )
        simulation.run_to_end()

        inventory = {zone: simulation.inventory[zone] for zone in city.zones}
        # Vans start the next slot where they stopped. Scooters that stayed on
        # board are put down there (or at the nearest zone) and stay in the city.
        for van in simulation.vans:
            if van.load:
                inventory[_nearest_zone(city, van.node)] += van.load
        vans = [VanSpec(van.id, van.node, van.capacity) for van in simulation.vans]

        reports.append(
            SlotReport(
                slot=slot,
                trips=len(trips),
                lost_with_rebalancing=lost,
                lost_without_rebalancing=lost_untouched,
                imbalance_before=before,
                imbalance_after=sum(
                    abs(inventory[zone] - scenario.target[zone]) for zone in city.zones
                ),
                planned_km=plan.total_km,
                actual_km=simulation.total_km,
                makespan_min=simulation.makespan_min,
                accidents=sum(event.kind == "accident" for event in simulation.events),
                scenario=scenario,
                plan=plan,
            )
        )
    return reports


def _nearest_zone(city: City, node: str) -> str:
    here = city.places[node]
    return min(city.zones, key=lambda zone: straight_line_km(here, city.places[zone]))
