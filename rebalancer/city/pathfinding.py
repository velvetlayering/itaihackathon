"""A* search over the city graph.

f(n) = g(n) + h(n)
  g(n)  travel time from the start, using the period travel times
  h(n)  straight-line distance to the goal / best effective speed on the map

"Effective speed" of a road is (straight-line km between its ends) / minutes.
No road can be crossed faster than the best of these values, so h never
overestimates (admissible). It also satisfies h(a) <= cost(a, b) + h(b) for
every road (consistent), so the first time A* pops the goal, the path is optimal.
"""

from __future__ import annotations

import heapq
from itertools import count

from rebalancer.city.traffic import RoadConditions
from rebalancer.core.models import City, PathResult, straight_line_km


class PathFinder:
    """A* for one fixed snapshot of road conditions, with a result cache.

    Create a new PathFinder whenever a closure or a jam changes the graph.
    """

    def __init__(self, city: City, conditions: RoadConditions) -> None:
        self.city = city
        self.conditions = conditions.copy()
        self.expanded_nodes = 0  # statistics for the presentation
        # Only two-way roads with equal times give the reverse path for free.
        self._symmetric = not city.is_directed
        self._cache: dict[tuple[str, str], PathResult | None] = {}
        self._minutes = {
            road.id: self.conditions.travel_minutes(road)
            for road in city.roads.values()
            if self.conditions.is_open(road.id)
        }
        self._best_speed = max(
            (
                straight_line_km(city.places[road.a], city.places[road.b])
                / self._minutes[road.id]
                for road in city.roads.values()
                if road.id in self._minutes
            ),
            default=0.0,
        )

    def heuristic(self, node: str, goal: str) -> float:
        if self._best_speed <= 0:
            return 0.0
        places = self.city.places
        return straight_line_km(places[node], places[goal]) / self._best_speed

    def find(self, start: str, goal: str) -> PathResult | None:
        """Fastest open path, or None when the goal cannot be reached."""
        key = (start, goal)
        if key not in self._cache:
            result = self._search(start, goal)
            self._cache[key] = result
            if self._symmetric:
                # Two-way roads with equal times: the reverse path is optimal too.
                self._cache[(goal, start)] = (
                    None
                    if result is None
                    else PathResult(
                        result.nodes[::-1], result.road_ids[::-1], result.minutes, result.km
                    )
                )
        return self._cache[key]

    def _search(self, start: str, goal: str) -> PathResult | None:
        if start == goal:
            return PathResult((start,), (), 0.0, 0.0)

        tie = count()  # keeps heap order deterministic
        open_heap = [(self.heuristic(start, goal), next(tie), start)]
        g = {start: 0.0}
        parent: dict[str, tuple[str, str]] = {}  # node -> (previous node, road id)
        closed: set[str] = set()

        while open_heap:
            _, _, node = heapq.heappop(open_heap)
            if node in closed:
                continue  # an older, worse entry of the same node
            if node == goal:
                return self._rebuild(start, goal, parent, g[goal])
            closed.add(node)
            self.expanded_nodes += 1

            for road in self.city.adjacency[node]:
                if road.id not in self._minutes:
                    continue  # blocked road
                neighbour = road.other(node)
                if neighbour in closed:
                    continue
                cost = g[node] + self._minutes[road.id]
                # PB-04: Equal travel times keep the first path regardless of distance.
                if cost < g.get(neighbour, float("inf")):
                    g[neighbour] = cost
                    parent[neighbour] = (node, road.id)
                    f = cost + self.heuristic(neighbour, goal)
                    heapq.heappush(open_heap, (f, next(tie), neighbour))
        return None

    def _rebuild(
        self, start: str, goal: str, parent: dict[str, tuple[str, str]], minutes: float
    ) -> PathResult:
        nodes, road_ids = [goal], []
        while nodes[-1] != start:
            previous, road_id = parent[nodes[-1]]
            road_ids.append(road_id)
            nodes.append(previous)
        km = sum(self.city.roads[road_id].km for road_id in road_ids)
        return PathResult(tuple(reversed(nodes)), tuple(reversed(road_ids)), minutes, km)
