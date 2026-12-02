"""Travel times for one period and the current set of closed roads."""

from __future__ import annotations

from dataclasses import dataclass, field

from rebalancer.core.models import Road, Slot


@dataclass
class RoadConditions:
    slot: Slot
    closed: set[str] = field(default_factory=set)

    def copy(self) -> RoadConditions:
        return RoadConditions(self.slot, set(self.closed))

    def is_open(self, road_id: str) -> bool:
        return road_id not in self.closed

    def travel_minutes(self, road: Road) -> float:
        """A van already on a closed edge still needs its original travel time."""
        return road.minutes_by_slot[self.slot]
