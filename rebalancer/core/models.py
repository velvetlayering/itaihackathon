"""Shared contracts. Every module imports from here and nothing else is shared.

Change this file only after agreeing with the owners of all four modules.

Units used everywhere: kilometres, minutes, minutes since 00:00.
Night runs past midnight, so 07:00 on the next day is minute 1860.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from math import asin, cos, radians, sin, sqrt
from typing import Any

VAN_CAPACITY = 10
DEFAULT_SERVICE_MIN = 2.0


class Slot(str, Enum):
    MORNING = "morning"
    DAYTIME = "daytime"
    EVENING = "evening"
    NIGHT = "night"


SLOT_HOURS: dict[Slot, tuple[int, int]] = {
    Slot.MORNING: (7 * 60, 10 * 60),
    Slot.DAYTIME: (10 * 60, 17 * 60),
    Slot.EVENING: (17 * 60, 22 * 60),
    Slot.NIGHT: (22 * 60, 31 * 60),
}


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
    """A road from `a` to `b`.

    An undirected road uses the same time in both directions.
    A `directed` road goes only from `a` to `b` (benchmark v2). The other
    direction is then a separate road with its own length and times.
    """

    id: str
    a: str
    b: str
    name: str
    type: RoadType
    km: float
    minutes_by_slot: dict[Slot, float]
    directed: bool = False

    def other(self, place_id: str) -> str:
        return self.b if place_id == self.a else self.a


@dataclass
class City:
    id: str
    name: str
    places: dict[str, Place]
    roads: dict[str, Road]
    van_depots: list[str] = field(default_factory=list)
    # Roads that leave each place
    adjacency: dict[str, list[Road]] = field(init=False, repr=False)
    # Directed road id -> id of the road in the opposite direction, if any
    reverse: dict[str, str] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.adjacency = {place_id: [] for place_id in self.places}
        for road in self.roads.values():
            if road.a not in self.places or road.b not in self.places:
                raise ValueError(f"Road {road.id} uses an unknown place")
            if road.a == road.b or road.km <= 0:
                raise ValueError(f"Road {road.id} must join two places and be longer than 0 km")
            self.adjacency[road.a].append(road)
            if not road.directed:
                self.adjacency[road.b].append(road)
        by_ends = {(r.a, r.b): r.id for r in self.roads.values() if r.directed}
        self.reverse = {
            road_id: by_ends[b, a] for (a, b), road_id in by_ends.items() if (b, a) in by_ends
        }

    @property
    def is_directed(self) -> bool:
        return any(road.directed for road in self.roads.values())

    def same_street(self, road_id: str) -> list[str]:
        """The road and, for a directed graph, the opposite direction too."""
        twin = self.reverse.get(road_id)
        return [road_id] if twin is None else sorted({road_id, twin})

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


@dataclass(frozen=True)
class RoadEvent:
    """Scripted road event, `at_min` is counted from the start of the work."""

    at_min: float
    road_id: str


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
    # Benchmark v2: the original case, and station ids by place id
    official_case: dict[str, Any] | None = None
    station_ids: dict[str, str] = field(default_factory=dict)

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
    a road segment or a stop. `load` is already on board.
    """

    id: str
    node: str
    capacity: int = VAN_CAPACITY
    load: int = 0
    ready_min: float = 0.0
    available: bool = True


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
    """`delta` above 0 means pick up, below 0 means drop off."""

    zone: str
    delta: int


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
    reason: str  # "unreachable", "no_counterpart", "deadline" or "on_board"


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
