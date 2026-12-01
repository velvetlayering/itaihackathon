"""Shared contracts. Every module imports from here and nothing else is shared.

Change this file only after agreeing with the owners of all four modules.

Units used everywhere: kilometres, minutes, minutes since 00:00.
Night runs past midnight, so 07:00 on the next day is minute 1860.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from math import asin, cos, inf, radians, sin, sqrt
from typing import Any

VAN_CAPACITY = 10
DEFAULT_SERVICE_MIN = 2.0


class Slot(str, Enum):
    MORNING = "morning"
    DAYTIME = "daytime"
    EVENING = "evening"
    NIGHT = "night"


SLOT_ORDER = (Slot.MORNING, Slot.DAYTIME, Slot.EVENING, Slot.NIGHT)

SLOT_HOURS: dict[Slot, tuple[int, int]] = {
    Slot.MORNING: (7 * 60, 10 * 60),
    Slot.DAYTIME: (10 * 60, 17 * 60),
    Slot.EVENING: (17 * 60, 22 * 60),
    Slot.NIGHT: (22 * 60, 31 * 60),
}


def next_slot(slot: Slot) -> Slot:
    return SLOT_ORDER[(SLOT_ORDER.index(slot) + 1) % len(SLOT_ORDER)]


class RoadType(str, Enum):
    HIGHWAY = "highway"
    CAUSEWAY = "causeway"
    ARTERIAL = "arterial"
    LOCAL = "local"


class PlaceKind(str, Enum):
    RESIDENTIAL = "residential"
    TRANSIT = "transit"
    UNIVERSITY = "university"
    BUSINESS = "business"
    MALL = "mall"
    PARK = "park"
    LEISURE = "leisure"
    JUNCTION = "junction"  # road crossing only, never holds scooters


# --------------------------------------------------------------------------
# City graph
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Place:
    id: str
    name: str
    kind: PlaceKind
    lat: float
    lon: float

    @property
    def is_zone(self) -> bool:
        return self.kind is not PlaceKind.JUNCTION


@dataclass(frozen=True)
class Road:
    """Two-way road. Closing it blocks both directions."""

    id: str
    a: str
    b: str
    name: str
    type: RoadType
    km: float
    # Optional explicit travel times per slot. They replace the traffic model,
    # which lets an external benchmark supply its own edge weights.
    minutes_by_slot: dict[Slot, float] | None = None

    def other(self, place_id: str) -> str:
        return self.b if place_id == self.a else self.a


@dataclass
class City:
    id: str
    name: str
    places: dict[str, Place]
    roads: dict[str, Road]
    van_depots: list[str] = field(default_factory=list)
    adjacency: dict[str, list[Road]] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.adjacency = {place_id: [] for place_id in self.places}
        for road in self.roads.values():
            if road.a not in self.places or road.b not in self.places:
                raise ValueError(f"Road {road.id} uses an unknown place")
            if road.a == road.b or road.km <= 0:
                raise ValueError(f"Road {road.id} must join two places and be longer than 0 km")
            self.adjacency[road.a].append(road)
            self.adjacency[road.b].append(road)

    @property
    def zones(self) -> list[str]:
        return [place.id for place in self.places.values() if place.is_zone]


def straight_line_km(a: Place, b: Place) -> float:
    """Great-circle distance between two places."""
    d_lat, d_lon = radians(b.lat - a.lat), radians(b.lon - a.lon)
    h = sin(d_lat / 2) ** 2 + cos(radians(a.lat)) * cos(radians(b.lat)) * sin(d_lon / 2) ** 2
    return 2 * 6371.0 * asin(sqrt(min(1.0, h)))


# --------------------------------------------------------------------------
# Task description
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class VanSpec:
    id: str
    start: str
    capacity: int = VAN_CAPACITY
    max_km: float = inf
    shift_min: float = inf  # own limit; the deadline of the scenario also applies


@dataclass(frozen=True)
class ScoreWeights:
    """Cost of a plan = missing x M + uncollected x C + total km.

    The default makes one missing scooter cost more than any detour. The goal is
    then lexicographic in practice: first move everything, then save distance.
    The shared benchmark brings its own weights.
    """

    missing: float = 1000.0
    uncollected: float = 1000.0


@dataclass(frozen=True)
class RoadEvent:
    """Scripted road event, `at_min` is counted from the start of the work."""

    at_min: float
    road_id: str
    action: str = "close"  # "close" or "open"
    reason: str = "accident"


@dataclass
class Scenario:
    """One rebalancing task: everything the planner needs."""

    id: str
    name: str
    city: City
    slot: Slot
    start_min: float
    deadline_min: float
    current: dict[str, int]
    target: dict[str, int]
    vans: list[VanSpec]
    service_min: float = DEFAULT_SERVICE_MIN
    closed_roads: frozenset[str] = frozenset()
    events: list[RoadEvent] = field(default_factory=list)
    description: str = ""
    # Rules of the shared benchmark. The defaults switch them off.
    service_per_scooter_min: float = 0.0
    depot: str | None = None  # vans unload here and must return at the end
    collect: dict[str, int] = field(default_factory=dict)  # low-battery scooters
    weights: ScoreWeights = ScoreWeights()
    official_case: dict[str, Any] | None = None  # original JSON for the evaluator

    @property
    def horizon_min(self) -> float:
        return self.deadline_min - self.start_min

    @property
    def imbalance(self) -> dict[str, int]:
        """Positive: scooters to pick up. Negative: scooters to drop off."""
        zones = self.current.keys() | self.target.keys()
        diff = {z: self.current.get(z, 0) - self.target.get(z, 0) for z in sorted(zones)}
        return {z: d for z, d in diff.items() if d != 0}


@dataclass(frozen=True)
class VanState:
    """Where a van can start its (remaining) work.

    `ready_min` counts from now. It is above 0 when the van must first finish
    a road segment, a U-turn or a stop. `load` (charged) and `low` (low-battery)
    scooters are already on board and share the capacity.
    """

    id: str
    node: str
    capacity: int = VAN_CAPACITY
    load: int = 0
    ready_min: float = 0.0
    low: int = 0
    max_km: float = inf  # distance that the van may still drive
    limit_min: float = inf  # minutes from now until the end of its shift


@dataclass(frozen=True)
class PathResult:
    nodes: tuple[str, ...]
    road_ids: tuple[str, ...]
    minutes: float
    km: float


# --------------------------------------------------------------------------
# Plan (the answer shown to the user and checked by the validator)
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Stop:
    """Actions at one place.

    `delta`    charged scooters: above 0 pick up, below 0 drop off
    `collect`  low-battery scooters: above 0 collect; below 0 unload, depot only
    """

    zone: str
    delta: int
    collect: int = 0

    @property
    def handled(self) -> int:
        return abs(self.delta) + abs(self.collect)


@dataclass(frozen=True)
class RouteLeg:
    stop: Stop
    path: PathResult
    depart_min: float
    arrive_min: float
    finish_min: float
    load_after: int


@dataclass
class VanRoute:
    van_id: str
    start: str
    legs: list[RouteLeg]
    km: float
    finish_min: float

    @property
    def stops(self) -> list[Stop]:
        return [leg.stop for leg in self.legs]


@dataclass(frozen=True)
class Unserved:
    """Scooters that the plan could not move, with the reason."""

    place: str  # zone id, or van id when the scooters are stuck on board
    amount: int  # same sign convention as `Scenario.imbalance`
    reason: str  # "unreachable", "no_counterpart", "limits" or "on_board"
    low_battery: bool = False  # True for scooters that should be collected


@dataclass
class Plan:
    routes: list[VanRoute]
    unserved: list[Unserved]
    algorithm: str = ""
    runtime_s: float = 0.0

    @property
    def total_km(self) -> float:
        return sum(route.km for route in self.routes)

    @property
    def makespan_min(self) -> float:
        return max((route.finish_min for route in self.routes), default=0.0)

    @property
    def complete(self) -> bool:
        return not self.unserved
