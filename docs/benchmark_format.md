# Benchmark v2

The shared benchmark contains 1000 synthetic weekday scenarios. There are 331
easy, 330 medium, 330 hard and 9 reference cases. Every scenario has 150–200
scooters and 2–5 vans that start empty and can carry 10 scooters each.
Station stock and targets are balanced in aggregate.

- Roads are directed. Each has a distance and a separate travel time for
  morning, daytime, evening and night.
- Stations are placed on graph nodes. Other nodes are intersections.
- Loading and unloading are instantaneous. A van starts at its own node
  and ends after its last stop.
- Each case sets a deadline. At a closure minute, the affected roads stop
  accepting new entries. A van already driving on one completes the edge.

The full schema and commands are documented in
[the benchmark README](../benchmarks/README.md).

## Solution and replay

`python -m rebalancer plan CASE --output solution.json` exports the stops and
the explicit `edge_ids` of each leg, plus `solution.reroutes.json` for the
visualizer. When a stop is at the current node, its `edge_ids` list is empty.
Stop IDs are station IDs. Road endpoints and reroute markers use node IDs.

The Python evaluator replays the output and checks connectivity, entry times,
stock, capacity and deadlines. We report its `complete`, `unmet_target`,
`distance_km` and `makespan_minutes`. Complete means all stations reach their
targets, all submitted stops are served and all vans finish empty. A lower
distance alone does not make an incomplete run better.

A solution with missing `edge_ids` uses the benchmark evaluator's fastest path
routing. The supplied Greedy baseline uses this mode. Compare its numbers as a
reference and label its routing mode on any shared table. A saved explicit
route proves a legal replay. The simulation and its separate reroute log show
when the planner reacted during execution.

## Format limits

The v2 route format has no wait action. During replanning, vans that have
already finished their work remain idle, so replay can reproduce departures.
An unfinished last drive ending at a station can be exported as a waypoint.
If a closure strands a van at an intersection, the evaluator cannot represent
that final drive. We report that extra distance separately.

The planner's v2 adapter expects a distinct graph node for each station,
as in the shared corpus.
