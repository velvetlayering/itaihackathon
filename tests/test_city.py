"""Module 1: map, traffic and A*."""

import pytest

from rebalancer.city.miami import load_miami
from rebalancer.city.pathfinding import PathFinder
from rebalancer.city.traffic import RoadConditions, neighbouring_roads
from rebalancer.core.models import Slot, straight_line_km


def all_pairs_minutes(city, conditions):
    """Floyd-Warshall: an independent way to get the fastest times."""
    nodes = list(city.places)
    far = float("inf")
    table = {a: {b: 0.0 if a == b else far for b in nodes} for a in nodes}
    for road in city.roads.values():
        if conditions.is_open(road.id):
            minutes = conditions.travel_minutes(road)
            table[road.a][road.b] = min(table[road.a][road.b], minutes)
            table[road.b][road.a] = min(table[road.b][road.a], minutes)
    for k in nodes:
        for a in nodes:
            for b in nodes:
                table[a][b] = min(table[a][b], table[a][k] + table[k][b])
    return table


def test_road_length_is_never_below_straight_line():
    city = load_miami()
    for road in city.roads.values():
        assert road.km >= straight_line_km(city.places[road.a], city.places[road.b]) - 1e-3


@pytest.mark.parametrize("slot", list(Slot))
def test_map_is_connected(slot):
    city = load_miami()
    finder = PathFinder(city, RoadConditions(slot))
    assert all(finder.find("gov_center", place) for place in city.places)


@pytest.mark.parametrize(
    "conditions",
    [
        RoadConditions(Slot.NIGHT),
        RoadConditions(Slot.EVENING),
        RoadConditions(
            Slot.MORNING,
            {"museum_park--j_watson", "j_rick--virginia_key"},
            {"j_bis36--j_alton41": 3.0, "edgewater--venetian": 1.5},
        ),
    ],
)
def test_a_star_is_optimal_and_heuristic_is_admissible_and_consistent(conditions):
    city = load_miami()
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
            assert not set(path.road_ids) & conditions.closed
    for goal in city.places:
        for road in city.roads.values():
            if conditions.is_open(road.id):
                minutes = conditions.travel_minutes(road)
                difference = finder.heuristic(road.a, goal) - finder.heuristic(road.b, goal)
                assert abs(difference) <= minutes + 1e-9


def test_traffic_changes_the_route():
    city = load_miami()
    paths = {
        slot: {
            (a, b): PathFinder(city, RoadConditions(slot)).find(a, b).road_ids
            for a in city.van_depots
            for b in city.zones
        }
        for slot in (Slot.NIGHT, Slot.EVENING)
    }
    assert paths[Slot.NIGHT] != paths[Slot.EVENING]


def test_closure_gives_a_detour_or_no_path():
    city = load_miami()
    free = PathFinder(city, RoadConditions(Slot.NIGHT)).find("gov_center", "alton5")
    blocked = PathFinder(city, RoadConditions(Slot.NIGHT, {"j_watson--alton5"}))
    assert blocked.find("gov_center", "alton5").minutes > free.minutes
    cut_off = PathFinder(city, RoadConditions(Slot.NIGHT, {"j_rick--virginia_key"}))
    assert cut_off.find("gov_center", "virginia_key") is None


def test_finder_keeps_its_own_copy_of_conditions():
    conditions = RoadConditions(Slot.NIGHT)
    finder = PathFinder(load_miami(), conditions)
    conditions.closed.add("j_rick--virginia_key")
    assert finder.find("gov_center", "virginia_key") is not None


def test_neighbouring_roads_exclude_the_road_itself():
    roads = neighbouring_roads(load_miami(), "j_watson--alton5")
    assert "museum_park--j_watson" in roads and "j_watson--alton5" not in roads
