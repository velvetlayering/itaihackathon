"""Create the three Miami demo scenarios. The result is always the same.

These are NOT the benchmark of the course. They show what the shared benchmark
does not have: a road network, traffic and scripted road closures.

The imbalance is not invented: we start from the target of the slot, replay
customer trips and compare the result with the target of the next slot.

The scripted closures were picked by hand on roads that our own plans use, so
every demo really triggers replanning. They are not random.

Run: python -m rebalancer.benchmarks.generate_demo
"""

from __future__ import annotations

from random import Random

from rebalancer.benchmarks.scenario_io import DEMO_DIR, save_scenario
from rebalancer.city.miami import load_miami
from rebalancer.core.models import (
    SLOT_HOURS,
    RoadEvent,
    Scenario,
    Slot,
    VanSpec,
    next_slot,
)
from rebalancer.simulation.demand import (
    apply_trips,
    draw_trips,
    rebalancing_window,
    target_inventory,
)


def make_scenario(
    scenario_id: str,
    level: str,
    name: str,
    description: str,
    slot: Slot,
    zone_count: int,
    scooters: int,
    van_count: int,
    trips: int,
    seed: int,
    hotspot: tuple[str, int] | None = None,
    events: list[RoadEvent] | None = None,
) -> Scenario:
    city = load_miami()
    rng = Random(f"benchmark-{level}-{seed}")
    zones = sorted(rng.sample(city.zones, zone_count))
    if hotspot and hotspot[0] not in zones:
        zones = sorted([hotspot[0], *zones[1:]])

    start, deadline = rebalancing_window(slot)
    inventory = target_inventory(city, slot, scooters, zones)
    requests = draw_trips(city, slot, SLOT_HOURS[slot][0], start, seed, trips, zones)
    inventory, _ = apply_trips(inventory, requests)

    # A crowd event: scooters from the fullest zones gather in one place.
    if hotspot:
        place, extra = hotspot
        for _ in range(extra):
            donor = max((z for z in zones if z != place), key=lambda z: (inventory[z], z))
            inventory[donor] -= 1
            inventory[place] += 1

    return Scenario(
        id=scenario_id,
        name=name,
        description=description,
        city=city,
        slot=slot,
        start_min=start,
        deadline_min=deadline,
        current=inventory,
        target=target_inventory(city, next_slot(slot), scooters, zones),
        vans=[VanSpec(f"V{i + 1}", node) for i, node in enumerate(city.van_depots[:van_count])],
        events=events or [],
    )


def build_demos() -> list[Scenario]:
    return [
        make_scenario(
            "miami_night",
            "easy",
            "Miami: quiet night",
            "10 zones, 150 scooters, 2 vans, free roads and a long time window.",
            Slot.NIGHT, 10, 150, 2, trips=40, seed=11,
            events=[RoadEvent(10, "mid_beach--north_beach", "close", "accident")],
        ),
        make_scenario(
            "miami_day",
            "medium",
            "Miami: before the evening",
            "22 zones, 175 scooters, 3 vans, daytime traffic and a 2-hour window.",
            Slot.DAYTIME, 22, 175, 3, trips=170, seed=22,
            events=[
                RoadEvent(17, "j_watson--alton5", "close", "accident"),
                RoadEvent(45, "j_i95_us1--vizcaya", "close", "road repairs"),
            ],
        ),
        make_scenario(
            "miami_rush",
            "hard",
            "Miami: evening rush after a match",
            "All 43 zones, 200 scooters, 5 vans, rush-hour traffic, a 2-hour window "
            "and a crowd at the ballpark that needs split visits.",
            Slot.EVENING, 43, 200, 5, trips=240, seed=33, hotspot=("ballpark", 14),
            events=[
                RoadEvent(12, "ballpark--j_836_27", "close", "accident"),
                RoadEvent(30, "edgewater--venetian", "close", "road repairs"),
                RoadEvent(60, "ballpark--j_836_27", "open", "accident cleared"),
            ],
        ),
    ]


def main() -> None:
    DEMO_DIR.mkdir(exist_ok=True)
    for scenario in build_demos():
        path = DEMO_DIR / f"{scenario.id}.json"
        save_scenario(scenario, path)
        print(f"Saved {path}")


if __name__ == "__main__":
    main()
