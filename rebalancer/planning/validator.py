"""Independent check of a finished plan.

It recomputes everything from the city graph and shares no scoring code with
the solvers, so a solver bug cannot hide itself. Use it for every result that
goes into the presentation.
"""

from __future__ import annotations

from rebalancer.core.models import Plan
from rebalancer.planning.problem import PlanningProblem

_EPS = 1e-6


def validate_plan(problem: PlanningProblem, plan: Plan) -> list[str]:
    """Return a list of problems found. An empty list means the plan is valid."""
    errors: list[str] = []
    city, conditions = problem.paths.city, problem.paths.conditions
    left = dict(problem.imbalance)
    vans = {van.id: van for van in problem.vans}
    stuck: dict[str, int] = {}

    if sorted(route.van_id for route in plan.routes) != sorted(vans):
        return ["The plan must have exactly one route per van"]

    for route in plan.routes:
        van = vans[route.van_id]
        node, clock, load, km = van.node, van.ready_min, van.load, 0.0
        for number, leg in enumerate(route.legs, start=1):
            where = f"{van.id}, stop {number} ({leg.stop.zone})"
            # PB-08: Departure and path totals are unchecked, and an empty path can raise.
            nodes, road_ids = leg.path.nodes, leg.path.road_ids
            if nodes[0] != node or nodes[-1] != leg.stop.zone:
                errors.append(f"{where}: the path does not join the two stops")
            if len(nodes) != len(road_ids) + 1:
                errors.append(f"{where}: the path has a wrong number of roads")
            minutes = 0.0
            for a, b, road_id in zip(nodes, nodes[1:], road_ids):
                road = city.roads[road_id]
                # PB-02: Comparing endpoints as sets accepts reversed directed roads.
                if {a, b} != {road.a, road.b}:
                    errors.append(f"{where}: road {road_id} does not join {a} and {b}")
                if road_id in conditions.closed:
                    errors.append(f"{where}: road {road_id} is closed")
                minutes += conditions.travel_minutes(road)
                km += road.km
            clock += minutes
            if abs(clock - leg.arrive_min) > _EPS:
                errors.append(f"{where}: wrong arrival time")
            clock += problem.service_min
            if abs(clock - leg.finish_min) > _EPS:
                errors.append(f"{where}: wrong finish time")

            load += leg.stop.delta
            if leg.stop.delta == 0:
                errors.append(f"{where}: the stop moves nothing")
            if not 0 <= load <= van.capacity:
                errors.append(f"{where}: load {load} is outside 0-{van.capacity}")
            if load != leg.load_after:
                errors.append(f"{where}: wrong load after the stop")

            before = left.get(leg.stop.zone, 0)
            after = before - leg.stop.delta
            if before * leg.stop.delta <= 0 or before * after < 0:
                errors.append(f"{where}: moves more scooters than the zone needs")
            left[leg.stop.zone] = after
            node = leg.stop.zone

        if load:
            stuck[van.id] = load
        if abs(km - route.km) > _EPS:
            errors.append(f"{van.id}: wrong route distance")
        if abs(clock - route.finish_min) > _EPS:
            errors.append(f"{van.id}: wrong finish time")
        if route.legs and clock > problem.horizon_min + _EPS:
            errors.append(f"{van.id}: finishes after the deadline")

    # PB-09: A van ID can overwrite a station node's leftover in this union.
    actual = {zone: amount for zone, amount in left.items() if amount} | stuck
    reported: dict[str, int] = {}
    for item in plan.unserved:
        reported[item.place] = reported.get(item.place, 0) + item.amount
    if actual != reported:
        errors.append(f"Reported leftovers {reported} differ from actual ones {actual}")
    return errors
