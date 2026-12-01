"""Travel time on a road: time slot, road type, accidents and closures.

Speeds and multipliers are modelling assumptions with a realistic shape
(rush hours are slower, bridges suffer the most). They are not measurements.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from rebalancer.core.models import City, Road, RoadType, Slot

FREE_FLOW_KMH: dict[RoadType, float] = {
    RoadType.HIGHWAY: 80.0,
    RoadType.CAUSEWAY: 60.0,
    RoadType.ARTERIAL: 42.0,
    RoadType.LOCAL: 28.0,
}

# Travel time is multiplied by this value. 1.0 means a free road.
SLOT_MULTIPLIER: dict[Slot, dict[RoadType, float]] = {
    Slot.MORNING: {
        RoadType.HIGHWAY: 1.9,
        RoadType.CAUSEWAY: 1.8,
        RoadType.ARTERIAL: 1.5,
        RoadType.LOCAL: 1.2,
    },
    Slot.DAYTIME: {
        RoadType.HIGHWAY: 1.2,
        RoadType.CAUSEWAY: 1.3,
        RoadType.ARTERIAL: 1.3,
        RoadType.LOCAL: 1.15,
    },
    Slot.EVENING: {
        RoadType.HIGHWAY: 2.2,
        RoadType.CAUSEWAY: 2.0,
        RoadType.ARTERIAL: 1.7,
        RoadType.LOCAL: 1.3,
    },
    Slot.NIGHT: {
        RoadType.HIGHWAY: 1.0,
        RoadType.CAUSEWAY: 1.0,
        RoadType.ARTERIAL: 1.0,
        RoadType.LOCAL: 1.0,
    },
}


@dataclass
class RoadConditions:
    """State of the road network at one moment."""

    slot: Slot
    closed: set[str] = field(default_factory=set)
    jams: dict[str, float] = field(default_factory=dict)  # road id -> multiplier

    def copy(self) -> "RoadConditions":
        return RoadConditions(self.slot, set(self.closed), dict(self.jams))

    def is_open(self, road_id: str) -> bool:
        return road_id not in self.closed

    def travel_minutes(self, road: Road) -> float:
        """Minutes needed to drive the whole road. Ignores closures on purpose:
        a van that makes a U-turn still has to leave a closed road."""
        if road.minutes_by_slot and self.slot in road.minutes_by_slot:
            base = road.minutes_by_slot[self.slot]
        else:
            free_flow = road.km / FREE_FLOW_KMH[road.type] * 60
            base = free_flow * SLOT_MULTIPLIER[self.slot][road.type]
        return base * self.jams.get(road.id, 1.0)


def neighbouring_roads(city: City, road_id: str) -> list[str]:
    """Roads that share an end point with the given road."""
    road = city.roads[road_id]
    touching = city.adjacency[road.a] + city.adjacency[road.b]
    return sorted({r.id for r in touching if r.id != road_id})
