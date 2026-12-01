"""Rare random accidents that cause traffic jams.

Accidents are drawn once, before the simulation starts. The result depends only
on the seed, never on the playback speed. An accident slows its road a lot and
the touching roads a little. It does not close the road: closures come from the
user or from the benchmark script.

All rates are modelling assumptions.
"""

from __future__ import annotations

from dataclasses import dataclass
from random import Random

from rebalancer.city.traffic import SLOT_MULTIPLIER, neighbouring_roads
from rebalancer.core.models import City, RoadType, Slot

# Expected accidents per road per hour on a free road. Over the whole map this
# gives roughly one accident per hour, so most roads never have one.
HOURLY_RATE: dict[RoadType, float] = {
    RoadType.HIGHWAY: 0.015,
    RoadType.CAUSEWAY: 0.012,
    RoadType.ARTERIAL: 0.007,
    RoadType.LOCAL: 0.003,
}
JAM_ON_ROAD = 3.0
JAM_NEARBY = 1.5
DURATION_MIN = (20.0, 45.0)


@dataclass(frozen=True)
class Accident:
    road_id: str
    start_min: float
    end_min: float


def draw_accidents(city: City, slot: Slot, horizon_min: float, seed: int) -> list[Accident]:
    """Poisson process per road: the gaps between accidents are exponential.

    Busy hours have more accidents, so the rate grows with the slot multiplier.
    """
    rng = Random(f"accidents-{seed}")
    accidents = []
    for road in city.roads.values():
        rate_per_min = HOURLY_RATE[road.type] * SLOT_MULTIPLIER[slot][road.type] / 60
        at = rng.expovariate(rate_per_min)
        while at < horizon_min:
            end = at + rng.uniform(*DURATION_MIN)
            accidents.append(Accident(road.id, at, end))
            at = end + rng.expovariate(rate_per_min)
    return sorted(accidents, key=lambda accident: accident.start_min)


def jam_multipliers(city: City, active: list[Accident]) -> dict[str, float]:
    """Combine active accidents. The strongest effect on each road wins."""
    jams: dict[str, float] = {}
    for accident in active:
        jams[accident.road_id] = max(jams.get(accident.road_id, 1.0), JAM_ON_ROAD)
        for road_id in neighbouring_roads(city, accident.road_id):
            jams[road_id] = max(jams.get(road_id, 1.0), JAM_NEARBY)
    return jams
