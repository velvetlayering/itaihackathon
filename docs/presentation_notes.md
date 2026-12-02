# Presentation notes

## Problem and responsibilities

We move shared scooters to target stations before the next period. The project
plans which vans to use, which stops to visit, how much to load and unload, and
which roads to follow. Fill in the team name, each of the five members' actual
responsibilities, any inactive member and the name of the team that created the
shared v2 benchmark before submitting.

## Algorithms from Introduction to AI

- **A\*** finds the fastest path in the current road graph. Its heuristic is
  straight-line distance divided by the best effective speed on that graph
  (Weeks 5–6).
- **Greedy** pairs surplus and deficit, then inserts pickup and delivery jobs
  into feasible routes (Week 5 and Tutorial 6).
- **Simulated Annealing** explores route changes and accepts some worse moves
  with probability `exp(-Δ/T)`. Cooling reduces that probability (Week 6).
- **Tabu Search** chooses among neighbours, temporarily remembers jobs changed
  by recent moves, and allows an exception when a move yields a new best plan
  (Week 6 and Tutorial 6).

## Simulation and validation

The four periods give distinct travel times on directed road edges. The
benchmark supplies the closures and the deadline. The initial solution has
no knowledge of future closures. When an event arrives, A* reroutes remaining
legs and the optimiser can rearrange future stops. Active vans finish any edge
they already entered. Replay checks the resulting explicit road IDs against
the benchmark rules.

The reference case `edge_closure_detour` ends **complete**, at **4.90 km** and
**8.00 min**. See the [defense guide](defense_guide.md) for the demo steps.

## Results and other teams

Use the [all-case results](results/shared_all_cases.md) and
[selected benchmarks](results/shared_selected.md). Show the complete count
and both required metrics. Attribute the original v2 cases, evaluator and
reference baselines to the benchmark team. Label their Greedy baseline as
evaluator routing. Attribute the source visualizer separately if it came from
another team.

The comparison of fleets on the same v2 case is an additional feature.
Report any fleet-size result separately from the benchmark's original fleet.

## Pros and cons

- Replays the roads driven, verifies capacity and stock, and explains effects
  of new closures in the visualizer.
- Runs locally and supports deterministic seeds and replayable JSON.
- Uses synthetic demand and road weights. The route optimizer is heuristic,
  and faster paths between stops may use more kilometres.
- The v2 format cannot encode waiting or a final drive ending at an
  intersection. Any distance omitted for that reason is reported separately.

## Future work

Use measured travel times, support time-dependent travel inside a period,
compare against exact solutions on small cases, and model road reopenings and
waiting if the shared evaluation format adds those actions.

## Source and submission

Include the source repository and follow the [submission checklist](submission_checklist.md).
