"""Module 1: vans on the road, accidents, demand and the full day."""

from random import Random
from statistics import mean

import pytest
from helpers import make_scenario, random_scenario

from rebalancer.city.miami import load_miami
from rebalancer.core.models import RoadEvent, Slot
from rebalancer.optimization.solver import solve
from rebalancer.planning.problem import problem_from_scenario
from rebalancer.planning.validator import validate_plan
from rebalancer.simulation.accidents import draw_accidents, jam_multipliers
from rebalancer.simulation.day import run_day
from rebalancer.simulation.demand import apply_trips, draw_trips, target_inventory
from rebalancer.simulation.engine import Simulation


def start(scenario, **options):
    plan = solve(problem_from_scenario(scenario), "sa", effort=0.05)
    return Simulation(scenario, plan, replan_effort=0.02, **options), plan


def scooters(simulation):
    return sum(simulation.inventory.values()) + sum(van.load for van in simulation.vans)


@pytest.mark.parametrize("step", [0.1, 1.7, 1000])
def test_simulation_matches_the_plan_for_any_time_step(step):
    simulation, plan = start(random_scenario(1))
    while not simulation.finished:
        simulation.advance(step)
    assert simulation.total_km == pytest.approx(plan.total_km)
    assert simulation.makespan_min == pytest.approx(plan.makespan_min)
    assert simulation.remaining_imbalance == {}


def test_van_turns_back_and_the_extra_way_is_counted():
    scenario = make_scenario({"virginia_key": 2, "grove": -2}, vans=["j_rick"])
    simulation, _ = start(scenario)
    simulation.advance(2.0)
    van = simulation.vans[0]
    driven = van.km
    assert van.road.id == "j_rick--virginia_key" and driven > 0
    simulation.close_road("j_rick--virginia_key")
    assert van.turning_back and van.heading == "j_rick"
    simulation.run_to_end()
    assert van.node == "j_rick"
    assert van.km == pytest.approx(2 * driven)
    assert van.finish_min == pytest.approx(4.0)
    assert {item.reason for item in simulation.unserved} == {"unreachable", "no_counterpart"}


def test_reopened_road_restores_the_work():
    scenario = make_scenario({"virginia_key": 2, "grove": -2}, vans=["j_rick"])
    simulation, _ = start(scenario)
    simulation.advance(2.0)
    simulation.close_road("j_rick--virginia_key")
    simulation.advance(1.0)
    simulation.open_road("j_rick--virginia_key")
    simulation.run_to_end()
    assert simulation.remaining_imbalance == {} and simulation.unserved == []


def test_unused_road_does_not_trigger_replanning():
    simulation, _ = start(make_scenario({"grove": 2, "dinner_key": -2}, vans=["grove"]))
    simulation.close_road("bay_village--north_beach")
    assert simulation.replans == [] and not simulation.pending_reoptimise
    assert simulation.events[-1].kind == "info"


def test_two_stage_mode_stops_at_the_event_and_waits():
    scenario = make_scenario({"lincoln": 4, "gov_center": -4}, vans=["gov_center"])
    simulation, plan = start(scenario, auto_reoptimise=False)
    road = plan.routes[0].legs[0].path.road_ids[-1]
    scenario.events = [RoadEvent(1.0, road)]
    simulation = Simulation(scenario, plan, auto_reoptimise=False, replan_effort=0.02)
    simulation.advance(50)
    assert simulation.now == pytest.approx(1.0)
    assert simulation.pending_reoptimise and simulation.replans == []
    assert simulation.reoptimise() is not None
    assert not simulation.pending_reoptimise and simulation.reoptimise() is None


@pytest.mark.parametrize("seed", range(12))
def test_random_closures_never_break_the_rules(seed):
    """Stress test: random closures and reopenings with accidents."""
    rng = Random(seed)
    scenario = random_scenario(seed, horizon=rng.choice([90, 200]))
    simulation, _ = start(scenario, seed=seed, random_accidents=True)
    total = scooters(simulation)
    roads = sorted(scenario.city.roads)
    for _ in range(12):
        simulation.advance(rng.uniform(0.5, 12))
        road = rng.choice(roads)
        used = [r for van in simulation.vans for r in simulation.remaining_roads(van)]
        if used and rng.random() < 0.6:
            road = rng.choice(used)
        if road in simulation.conditions.closed:
            simulation.open_road(road)
        else:
            simulation.close_road(road)

        assert scooters(simulation) == total
        for van in simulation.vans:
            assert 0 <= van.load <= van.capacity
            planned = set(simulation.remaining_roads(van))
            assert not planned & simulation.conditions.closed
            assert (
                van.road is None
                or van.turning_back
                or van.road.id not in simulation.conditions.closed
            )
    simulation.run_to_end()
    assert simulation.makespan_min <= scenario.horizon_min + 25  # accidents or a last U-turn
    for zone, amount in simulation.remaining_imbalance.items():
        assert amount * scenario.imbalance[zone] > 0  # no zone is overfilled


def test_replanned_rest_of_the_work_is_valid():
    simulation, _ = start(random_scenario(2))
    simulation.advance(15)
    used = [r for van in simulation.vans for r in simulation.remaining_roads(van)]
    simulation.close_road(used[0])
    result = simulation.replans[-1]
    assert validate_plan(simulation.current_problem(), result.plan) == []


def test_accidents_depend_only_on_the_seed_and_are_rare():
    city = load_miami()
    assert draw_accidents(city, Slot.EVENING, 120, 1) == draw_accidents(
        city, Slot.EVENING, 120, 1
    )
    counts = [len(draw_accidents(city, Slot.DAYTIME, 60, seed)) for seed in range(200)]
    assert 0.4 < mean(counts) < 1.5
    accident = next(a for seed in range(9) for a in draw_accidents(city, Slot.EVENING, 120, seed))
    jams = jam_multipliers(city, [accident])
    assert jams[accident.road_id] == 3.0 and set(jams.values()) == {3.0, 1.5}


def test_targets_add_up_and_follow_the_brief():
    city = load_miami()
    for slot in Slot:
        for total in (150, 175, 200):
            target = target_inventory(city, slot, total)
            assert sum(target.values()) == total and min(target.values()) >= 1
    morning = target_inventory(city, Slot.MORNING, 180)
    assert morning["little_haiti"] > morning["airport"]


def test_average_rental_matches_the_brief_and_battery_is_enough():
    city = load_miami()
    trips = [t for slot in Slot for t in draw_trips(city, slot, 0, 200, seed=1)]
    assert 10 <= mean(trip.minutes for trip in trips) <= 12
    assert max(trip.minutes for trip in trips) < 40


def test_trips_keep_the_number_of_scooters():
    city = load_miami()
    inventory = target_inventory(city, Slot.MORNING, 180)
    after, lost = apply_trips(inventory, draw_trips(city, Slot.MORNING, 420, 510, 3))
    assert sum(after.values()) == 180 and min(after.values()) >= 0 and lost >= 0


def test_full_day_keeps_every_scooter():
    reports = run_day(load_miami(), 180, 3, "greedy", seed=2)
    assert [report.slot for report in reports] == list(Slot)
    for report in reports:
        assert sum(report.scenario.current.values()) == 180
        assert sum(report.scenario.target.values()) == 180
    assert sum(r.lost_with_rebalancing for r in reports) < sum(
        r.lost_without_rebalancing for r in reports
    )


def test_projection_and_real_route_match_the_final_result():
    scenario = random_scenario(6)
    simulation, plan = start(scenario)
    first = simulation.projection()
    assert first.km == pytest.approx(plan.total_km)
    assert first.makespan_min == pytest.approx(plan.makespan_min)
    simulation.advance(13.3)
    used = [r for van in simulation.vans for r in simulation.remaining_roads(van)]
    simulation.close_road(used[0])
    comparison = simulation.comparison
    assert comparison.before.km == pytest.approx(first.km)
    assert comparison.final is not None
    expected = simulation.projection()
    simulation.run_to_end()
    assert simulation.total_km == pytest.approx(expected.km)
    assert simulation.makespan_min == pytest.approx(expected.makespan_min)
    assert simulation.projection().missing == expected.missing == 0
    for van in simulation.vans:
        assert sum(visit.km for visit in van.done) <= van.km + 1e-6
        for visit in van.done:
            assert visit.nodes[-1] == visit.stop.zone
            for a, b in zip(visit.nodes, visit.nodes[1:]):
                assert a == b or any(r.other(a) == b for r in scenario.city.adjacency[a])


def test_event_log_follows_the_clock():
    simulation, _ = start(random_scenario(1))
    simulation.advance(1000)
    times = [event.at_min for event in simulation.events]
    assert times == sorted(times) and len(times) > 5
