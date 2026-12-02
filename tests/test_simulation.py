"""Drive benchmark routes and apply closures at their exact event times."""

import pytest

from rebalancer.benchmarks import official
from rebalancer.benchmarks.scenario_io import load_case
from rebalancer.optimization.solver import solve
from rebalancer.planning.problem import problem_from_scenario
from rebalancer.planning.validator import validate_plan
from rebalancer.simulation.engine import Simulation


def start(case_id, **options):
    scenario = load_case(case_id)
    plan = solve(problem_from_scenario(scenario), "greedy")
    return Simulation(scenario, plan, "greedy", **options), plan


@pytest.mark.parametrize("step", [0.1, 1.7, 1000])
def test_closure_and_replay_are_independent_of_step(step):
    simulation, plan = start("edge_closure_detour")
    assert plan.makespan_min == pytest.approx(4)
    while not simulation.finished:
        simulation.advance(step)
    solution = official.solution_from_simulation(simulation)
    replayed = official.evaluate(simulation.scenario, solution)
    assert replayed["complete"]
    assert simulation.total_km == pytest.approx(replayed["distance_km"]) == pytest.approx(4.9)
    assert simulation.makespan_min == pytest.approx(replayed["makespan_minutes"]) == pytest.approx(8)
    assert simulation.remaining_imbalance == {}
    assert len(simulation.reroutes) == 1
    assert simulation.reroutes[0]["new_edge_ids"] == ["X_C", "C_D"]


def test_a_van_finishes_the_edge_it_entered_before_closure():
    simulation, _ = start("edge_closure_during_traversal")
    simulation.run_to_end()
    assert simulation.reroutes == []
    assert simulation.vans[0].done[-1].road_ids == ("A_X", "X_D")
    assert simulation.makespan_min == pytest.approx(4)


def test_second_stage_waits_for_the_caller_when_requested():
    simulation, _ = start("edge_closure_at_junction", auto_reoptimise=False)
    simulation.advance(50)
    assert simulation.now == pytest.approx(2)
    assert simulation.pending_reoptimise
    problem = simulation.current_problem()
    result = simulation.reoptimise()
    assert result is not None
    assert validate_plan(problem, result.plan) == []
    assert not simulation.pending_reoptimise
    simulation.run_to_end()
    assert simulation.remaining_imbalance == {}


def test_the_log_and_station_stock_remain_consistent():
    simulation, _ = start("medium_daytime_s11")
    total = sum(simulation.inventory.values())
    while not simulation.finished:
        simulation.advance(3.21)
        assert sum(simulation.inventory.values()) + sum(van.load for van in simulation.vans) == total
        assert all(0 <= van.load <= van.capacity for van in simulation.vans)
        assert all(
            not set(simulation.remaining_roads(van)) & simulation.conditions.closed
            for van in simulation.vans
        )
    times = [entry.at_min for entry in simulation.events]
    assert times == sorted(times) and len(times) > 5
