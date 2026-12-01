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
    depot = problem.depot
    left, left_low = dict(problem.imbalance), dict(problem.collect)
    vans = {van.id: van for van in problem.vans}
    stuck: dict[str, int] = {}

    if sorted(route.van_id for route in plan.routes) != sorted(vans):
        return ["The plan must have exactly one route per van"]

    for route in plan.routes:
        van = vans[route.van_id]
        node, clock, km = van.node, van.ready_min, 0.0
        charged, low = van.load, van.low
        for number, leg in enumerate(route.legs, start=1):
            where = f"{van.id}, stop {number} ({leg.stop.zone})"
            nodes, road_ids = leg.path.nodes, leg.path.road_ids
            if nodes[0] != node or nodes[-1] != leg.stop.zone:
                errors.append(f"{where}: the path does not join the two stops")
            if len(nodes) != len(road_ids) + 1:
                errors.append(f"{where}: the path has a wrong number of roads")
            minutes = 0.0
            for a, b, road_id in zip(nodes, nodes[1:], road_ids):
                road = city.roads[road_id]
                if {a, b} != {road.a, road.b}:
                    errors.append(f"{where}: road {road_id} does not join {a} and {b}")
                if road_id in conditions.closed:
                    errors.append(f"{where}: road {road_id} is closed")
                minutes += conditions.travel_minutes(road)
                km += road.km
            clock += minutes
            if abs(clock - leg.arrive_min) > _EPS:
                errors.append(f"{where}: wrong arrival time")
            stop = leg.stop
            if stop.zone != depot:
                clock += problem.service_min
            clock += (abs(stop.delta) + abs(stop.collect)) * problem.service_per_scooter_min
            if abs(clock - leg.finish_min) > _EPS:
                errors.append(f"{where}: wrong finish time")

            node = stop.zone
            if node == depot:
                if (stop.delta, stop.collect) != (-charged, -low):
                    errors.append(f"{where}: a van must unload everything at the depot")
                charged = low = 0
            else:
                charged += stop.delta
                low += stop.collect
                if not stop.delta and not stop.collect:
                    errors.append(f"{where}: the stop moves nothing")
                before = left.get(node, 0)
                after = before - stop.delta
                if stop.delta and (before * stop.delta <= 0 or before * after < 0):
                    errors.append(f"{where}: moves more scooters than the zone needs")
                left[node] = after
                if not 0 <= stop.collect <= left_low.get(node, 0):
                    errors.append(f"{where}: collects more scooters than required")
                left_low[node] = left_low.get(node, 0) - stop.collect
            if charged < 0 or low < 0 or charged + low > van.capacity:
                errors.append(f"{where}: load {charged} + {low} breaks 0-{van.capacity}")
            if charged + low != leg.load_after:
                errors.append(f"{where}: wrong load after the stop")

        if charged + low:
            stuck[van.id] = charged + low
        if depot is not None and node != depot and problem.reachable(node, depot):
            errors.append(f"{van.id}: does not return to the depot")
        # A van without tasks may only drive home, and that is always allowed.
        has_tasks = any(leg.stop.zone != depot for leg in route.legs)
        if has_tasks and km > van.max_km + _EPS:
            errors.append(f"{van.id}: drives farther than allowed")
        if has_tasks and clock > min(problem.horizon_min, van.limit_min) + _EPS:
            errors.append(f"{van.id}: finishes after the deadline")
        if abs(km - route.km) > _EPS:
            errors.append(f"{van.id}: wrong route distance")
        if abs(clock - route.finish_min) > _EPS:
            errors.append(f"{van.id}: wrong finish time")

    actual = {(zone, False): amount for zone, amount in left.items() if amount}
    actual |= {(zone, True): amount for zone, amount in left_low.items() if amount}
    actual |= {(van_id, False): amount for van_id, amount in stuck.items()}
    reported: dict[tuple[str, bool], int] = {}
    for item in plan.unserved:
        key = (item.place, item.low_battery)
        reported[key] = reported.get(key, 0) + item.amount
    if actual != reported:
        errors.append(f"Reported leftovers {reported} differ from actual ones {actual}")
    return errors
