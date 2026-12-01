"""Customer trips: where scooters are needed and where they end up.

The weights turn the demand patterns from the brief into numbers: a place kind
with weight 6 attracts six times more trips than a kind with weight 1. Weights,
trip counts and speed are modelling assumptions, not measured data.
"""

from __future__ import annotations

import heapq
from dataclasses import dataclass
from math import exp
from random import Random

from rebalancer.core.models import SLOT_HOURS, City, PlaceKind, Slot, straight_line_km

K = PlaceKind

# Where trips start in each slot. Target inventories use the same weights,
# because scooters should wait where the next trips begin.
ORIGIN_WEIGHT: dict[Slot, dict[PlaceKind, float]] = {
    Slot.MORNING: {K.RESIDENTIAL: 6, K.TRANSIT: 2, K.UNIVERSITY: 1, K.BUSINESS: 1,
                   K.MALL: 1, K.PARK: 1, K.LEISURE: 1},
    Slot.DAYTIME: {K.RESIDENTIAL: 2, K.TRANSIT: 5, K.UNIVERSITY: 4, K.BUSINESS: 4,
                   K.MALL: 3, K.PARK: 2, K.LEISURE: 2},
    Slot.EVENING: {K.RESIDENTIAL: 1, K.TRANSIT: 6, K.UNIVERSITY: 3, K.BUSINESS: 5,
                   K.MALL: 3, K.PARK: 2, K.LEISURE: 2},
    Slot.NIGHT: {K.RESIDENTIAL: 2, K.TRANSIT: 1, K.UNIVERSITY: 1, K.BUSINESS: 1,
                 K.MALL: 1, K.PARK: 1, K.LEISURE: 3},
}

# Where trips end in each slot.
DESTINATION_WEIGHT: dict[Slot, dict[PlaceKind, float]] = {
    Slot.MORNING: {K.RESIDENTIAL: 1, K.TRANSIT: 6, K.UNIVERSITY: 5, K.BUSINESS: 3,
                   K.MALL: 1, K.PARK: 1, K.LEISURE: 1},
    Slot.DAYTIME: {K.RESIDENTIAL: 1, K.TRANSIT: 1, K.UNIVERSITY: 1, K.BUSINESS: 5,
                   K.MALL: 5, K.PARK: 5, K.LEISURE: 3},
    Slot.EVENING: {K.RESIDENTIAL: 6, K.TRANSIT: 1, K.UNIVERSITY: 1, K.BUSINESS: 1,
                   K.MALL: 2, K.PARK: 4, K.LEISURE: 5},
    Slot.NIGHT: {K.RESIDENTIAL: 2, K.TRANSIT: 1, K.UNIVERSITY: 1, K.BUSINESS: 1,
                 K.MALL: 1, K.PARK: 1, K.LEISURE: 1},
}

TRIPS_PER_SLOT: dict[Slot, int] = {
    Slot.MORNING: 150,
    Slot.DAYTIME: 260,
    Slot.EVENING: 240,
    Slot.NIGHT: 40,
}

SCOOTER_KMH = 15.0
STREET_FACTOR = 1.25  # streets are longer than the straight line
TYPICAL_TRIP_KM = 1.5  # straight line; gives rentals of about 10-12 minutes
MAX_TRIP_KM = 5.0  # far below the 20 km minimum battery range from the brief


@dataclass(frozen=True)
class Trip:
    start_min: float
    end_min: float
    origin: str
    destination: str

    @property
    def minutes(self) -> float:
        return self.end_min - self.start_min


def target_inventory(
    city: City, slot: Slot, total: int, zones: list[str] | None = None
) -> dict[str, int]:
    """Share `total` scooters between zones by origin weight, at least 1 each."""
    zones = city.zones if zones is None else zones
    if total < len(zones):
        raise ValueError("There must be at least one scooter per zone")
    weights = {z: ORIGIN_WEIGHT[slot][city.places[z].kind] for z in zones}
    spare = total - len(zones)
    exact = {z: spare * weights[z] / sum(weights.values()) for z in zones}
    result = {z: 1 + int(exact[z]) for z in zones}
    # Largest remainder method: the rounded numbers still add up to the total.
    by_remainder = sorted(zones, key=lambda z: (int(exact[z]) - exact[z], z))
    for zone in by_remainder[: total - sum(result.values())]:
        result[zone] += 1
    return result


def draw_trips(
    city: City,
    slot: Slot,
    start_min: float,
    end_min: float,
    seed: int,
    count: int | None = None,
    zones: list[str] | None = None,
) -> list[Trip]:
    """Draw trip requests. They do not depend on where the scooters are, so
    different strategies can be compared on exactly the same demand."""
    rng = Random(f"trips-{slot.value}-{seed}")
    zones = city.zones if zones is None else zones
    if len(zones) < 2:
        return []
    count = TRIPS_PER_SLOT[slot] if count is None else count
    origin_weights = [ORIGIN_WEIGHT[slot][city.places[z].kind] for z in zones]

    trips = []
    for _ in range(count):
        origin = rng.choices(zones, origin_weights)[0]
        others = [z for z in zones if z != origin]
        km = {z: straight_line_km(city.places[origin], city.places[z]) for z in others}
        near = [z for z in others if km[z] <= MAX_TRIP_KM] or [min(others, key=km.get)]
        weights = [
            DESTINATION_WEIGHT[slot][city.places[z].kind]
            * exp(-abs(km[z] - TYPICAL_TRIP_KM))
            for z in near
        ]
        destination = rng.choices(near, weights)[0]
        start = rng.uniform(start_min, end_min)
        minutes = km[destination] * STREET_FACTOR / SCOOTER_KMH * 60
        trips.append(Trip(start, start + minutes, origin, destination))
    return sorted(trips, key=lambda trip: trip.start_min)


def apply_trips(inventory: dict[str, int], trips: list[Trip]) -> tuple[dict[str, int], int]:
    """Move scooters along the trips. Return the inventory and the lost trips.

    A request is lost when its zone has no free scooter. Scooters on the way
    are free again only after they arrive. All trips end before the vans start.
    """
    result = dict(inventory)
    riding: list[tuple[float, str]] = []
    lost = 0
    for trip in trips:
        while riding and riding[0][0] <= trip.start_min:
            zone = heapq.heappop(riding)[1]
            result[zone] = result.get(zone, 0) + 1
        if result.get(trip.origin, 0) <= 0:
            lost += 1
            continue
        result[trip.origin] -= 1
        heapq.heappush(riding, (trip.end_min, trip.destination))
    for _, zone in riding:
        result[zone] = result.get(zone, 0) + 1
    return result, lost


def rebalancing_window(slot: Slot) -> tuple[float, float]:
    """Vans work at the end of a slot and must finish before the next one."""
    length = {Slot.MORNING: 90, Slot.DAYTIME: 120, Slot.EVENING: 120, Slot.NIGHT: 360}
    end = SLOT_HOURS[slot][1]
    return end - length[slot], end
