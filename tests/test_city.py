"""Check A* independently on the directed benchmark graph."""

import pytest

from rebalancer.benchmarks.scenario_io import load_case
from rebalancer.city.pathfinding import PathFinder
from rebalancer.city.traffic import RoadConditions
from rebalancer.core.models import Slot


def all_pairs_minutes(city, conditions):
    nodes = city.places.keys()
    table = {a: {b: 0.0 if a == b else float("inf") for b in nodes} for a in nodes}
    for road in city.roads.values():
        if conditions.is_open(road.id):
            table[road.a][road.b] = min(table[road.a][road.b], conditions.travel_minutes(road))
    for k in nodes:
        for a in nodes:
            for b in nodes:
                table[a][b] = min(table[a][b], table[a][k] + table[k][b])
    return table


@pytest.mark.parametrize("slot", list(Slot))
@pytest.mark.parametrize("with_closure", [False, True])
def test_a_star_matches_floyd_warshall(slot, with_closure):
    scenario = load_case("medium_daytime_s11")
    city = scenario.city
    closed = {event.road_id for event in scenario.events} if with_closure else set()
    conditions = RoadConditions(slot, closed)
    finder = PathFinder(city, conditions)
    exact = all_pairs_minutes(city, conditions)
    for start in city.places:
        for goal in city.places:
            path = finder.find(start, goal)
            if path is None:
                assert exact[start][goal] == float("inf")
                continue
            assert path.minutes == pytest.approx(exact[start][goal])
            assert finder.heuristic(start, goal) <= exact[start][goal] + 1e-9
            assert path.nodes[0] == start and path.nodes[-1] == goal
            assert not set(path.road_ids) & closed
            for a, b, edge_id in zip(path.nodes, path.nodes[1:], path.road_ids):
                edge = city.roads[edge_id]
                assert (a, b) == (edge.a, edge.b)
    for goal in city.places:
        for road in city.roads.values():
            if conditions.is_open(road.id):
                assert finder.heuristic(road.a, goal) <= (
                    conditions.travel_minutes(road) + finder.heuristic(road.b, goal) + 1e-9
                )


def test_directions_and_periods_are_independent():
    city = load_case("edge_closure_detour").city
    morning = PathFinder(city, RoadConditions(Slot.MORNING))
    evening = PathFinder(city, RoadConditions(Slot.EVENING))
    assert morning.find("X", "D").road_ids == ("X_D",)
    assert morning.find("D", "X").road_ids == ("D_X",)
    assert evening.find("X", "D").road_ids == ("X_C", "C_D")


def test_finder_keeps_its_own_copy_of_conditions():
    city = load_case("edge_closure_detour").city
    conditions = RoadConditions(Slot.MORNING)
    finder = PathFinder(city, conditions)
    conditions.closed.add("X_D")
    assert finder.find("X", "D").road_ids == ("X_D",)
    detour = PathFinder(city, conditions)
    assert detour.find("X", "D").road_ids == ("X_C", "C_D")
    assert detour.find("D", "X").road_ids == ("D_X",)
