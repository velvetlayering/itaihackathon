# Presentation notes

Use this as source material for the defense deck. The main talk has **10 minutes
including the prototype demonstration**, followed by **5 minutes of questions**.
The suggested slides below cover the required material. Keep equations, detailed
benchmarks and experimental settings in backup slides if speaking time is tight.

This guide describes benchmark v2 on `main`, including the optional Module 3
experiments. The course requirements come from Week 14 lecture slides 15–25.
See the [defense guide](defense_guide.md) for a timed script and
[submission checklist](submission_checklist.md) for the hand-in.

The rubric gives 3 points to the prototype demo, 2 to methodology and 2 to
individual impact. Presentation quality, Pros & Cons and Future Work each
carry 1 point. The separate bonus covers problem-related extra functionality.

## 1. Title and problem

> **Smart Rebalancing and Routing of Shared Scooters**
>
> Where should each van go, how many scooters should it move, and which roads
> should it use when traffic and road closures affect travel?

The station targets describe how many scooters should be ready for the next
period. A station above target supplies scooters. A station below target needs
deliveries. We plan pickups and drops, assign them to vans, construct routes and
update the unfinished work when a road closes.

**Suggested graphic:** one surplus station, one deficit station, and a van with
capacity 10. Show a transfer of 6 scooters and two possible routes between the
stations. Keep the example small enough to explain in 20 seconds.

## 2. Team responsibilities

The course requires actual responsibilities for all five members and explicit
identification of any inactive member. Replace the placeholders using what
each person did. Shared work can appear under multiple names with specific
contributions. Each presenter should be ready to explain their own decisions
and the overall system.

| Member | Work to record on the slide | Evidence to bring to Q&A |
| --- | --- | --- |
| [Name 1] | [Feature, design decision, or implementation] | [Code, test, or demonstration] |
| [Name 2] | [Feature, design decision, or implementation] | [Code, test, or demonstration] |
| [Name 3] | [Feature, design decision, or implementation] | [Code, test, or demonstration] |
| [Name 4] | [Feature, design decision, or implementation] | [Code, test, or demonstration] |
| [Name 5] | [Feature, design decision, or implementation; state if inactive] | [Code, test, or demonstration] |

Possible areas to name, where applicable: graph and traffic model, Greedy and
route validation, SA and Tabu, dynamic simulation, benchmark adapter and
analysis, visualizer integration, experiments and reproducibility.

## 3. Model and constraints

- The shared **benchmark v2** has 1,000 synthetic weekday cases: 331 easy,
  330 medium, 330 hard and 9 reference cases.
- Each case has 150–200 scooters and 2–5 initially empty vans. Each van carries
  at most 10 scooters. The sum of station targets equals the initial supply.
- The city is a directed graph. A road has a length in kilometres and travel
  times for morning, daytime, evening and night. Stations occupy some nodes.
  Other nodes are intersections.
- Routes must finish by the case deadline. Pickups and drops are instantaneous
  and vans end at their last stop.
- The benchmark supplies the target stock for each period. The prototype
  models fleet rebalancing with those targets and the course assumption that
  charging is automatic.

**Decision order:** reduce unmet demand, then minimize kilometres, then use
the longest van time as a tie-breaker. Capacity, pickup before delivery and
deadlines are constraints. In the results, check whether a run is complete
before comparing its distance or time.

[Benchmark format](benchmark_format.md) · [Graph and simulation](modules/1_city_and_simulation.md)

## 4. System flow

> Case v2 → station imbalances and road graph → A* paths → Greedy initial plan →
> optional SA or Tabu improvement → simulation with road events →
> official Python evaluator → routes and metrics in the browser.

The initial plan starts with the open graph. The simulator receives the
scheduled events at their event times. It tracks each van’s position, what it
carries and which stops remain. The Python evaluator replays the driven road
IDs. The browser displays the evaluated replay and the separate reroute log.

The solver produces an **allocation plan** and **one route sheet per van**.
The route sheet shows stop order, quantities picked up or dropped, the roads
driven, travel times and remaining load. Point to these during the demo.

## 5. Algorithms from the course

| Algorithm | Role and mechanism | What to say on the slide |
| --- | --- | --- |
| **A\*** | Chooses the fastest open path for each leg. Priority is elapsed travel time plus a lower bound to the destination. | “A* chooses roads between stops.” |
| **Greedy** | Pairs reachable surplus and deficit zones, splits shipments by van capacity, then inserts each pickup and drop into a feasible route at the smallest additional distance. | “Greedy gives us a workable initial plan quickly.” |
| **Simulated Annealing** | Samples route edits and sometimes accepts a worse move with probability `exp(-Δ/T)`. Cooling reduces that probability as the search progresses. Keeps the best plan found. | “Annealing explores alternatives early, then becomes more selective.” |
| **Tabu Search** | Samples candidate edits and temporarily marks recently changed jobs as tabu. An edit that improves the best plan can override the restriction. Keeps the best plan found. | “Tabu remembers recent moves so the search can explore other plans.” |

**Backup detail:** A* uses straight-line distance divided by the best effective
speed over open edges. Effective speed is straight-line distance between the
endpoints divided by the edge’s travel time. The triangle inequality gives a
lower bound on remaining time. It finds a time-optimal leg for a fixed road
snapshot. The fleet assignment and stop order are a separate heuristic search.

**Backup detail:** a job is a source, a destination and a quantity. A route
can move a job to another van, change its stop order, split quantities or
change source–destination pairings. The checker rejects moves that break
precedence, capacity, reachability or the remaining time. SA uses a weighted
energy to make acceptance probabilistic. The final candidate is selected by
the planner’s ordered objective.

[Planning and benchmarks](modules/2_planning_and_benchmarks.md) ·
[Optimization and replanning](modules/3_optimization_and_replanning.md)

## 6. Road closures and replanning

1. At the event minute, remove the closed roads from future paths. A van
   already on a closing edge finishes that edge.
2. **Detour and repair:** recompute paths from the vans’ current states. Keep
   unfinished work where possible. If a stop becomes infeasible, repair the
   plan using the remaining stock, loads and time.
3. **Improve:** try to rearrange the remaining work, applying the improved
   plan when it beats the repaired one. Cargo already picked up stays on the
   same van. Vans that have finished remain idle because the v2 replay format
   has no wait action.
4. Save the actually driven edges and record when and where each reroute
   happened. The evaluator checks the route. The separate log drives the
   reroute markers.

**Live example:** `edge_single_transfer` with Greedy. The initial result is
**2.00 km / 4.00 min**. While the van is moving, close **X ↔ D** around
minute **0.5**. The planner uses **A → X → C → D**. The result remains
complete at **3.40 km / 8.00 min**, with one reroute. The
[defense guide](defense_guide.md#live-demonstration) has the exact buttons and
a backup case with a scripted closure.

## 7. Benchmark results for the main slide

**Saved full-corpus run:** 1,000 cases, `seed=1`, `effort=0.01` for the
initial search. The replanner uses its own iteration budget. Mean distance
and longest van time below use complete runs. `Complete` means every target is
met, all submitted stops are served and all vans finish empty.

| Our method | Complete | Mean total distance | Mean longest van time |
| --- | ---: | ---: | ---: |
| Greedy | 1,000 / 1,000 | 40.18 km | 46.35 min |
| Simulated Annealing | 1,000 / 1,000 | 34.98 km | 41.16 min |
| Tabu Search | 1,000 / 1,000 | 34.10 km | 40.88 min |

Suggested takeaway: **“All three methods completed all 1,000 cases in this run.
Tabu reduced mean distance by about 15% compared with our Greedy and had a
lower mean longest van time.”** The strength of that result is limited to
the saved cases, settings and seed.

**Optional reference row:** benchmark-supplied Greedy completed 1,000 cases
with **101.24 km** and **65.71 min** on average. Label it *evaluator routing*.
It supplies stop plans and delegates paths to the evaluator. Our three
methods submit explicit `edge_ids`; report the two routing modes separately.

**Optional worked example:** the selected-case report has 12 cases at
`effort=1.0`, one seed. On `easy_morning_s11`, our Greedy recorded
**10.23 km / 24.81 min** and SA and Tabu each recorded **6.30 km / 17.79 min**.
These are a separate experiment from the 1,000-case run. The report includes
a full route sheet for that result.

**Measurement caveat:** in 23 of the 3,000 saved runs of our three methods, a
final drive ended at an intersection. The v2 solution format can only end a
leg at a station. The CSV records additional distance in `unexported_km`.
Say *evaluator-reported distance* when presenting the aggregate.

[All-case report](results/shared_all_cases.md) · [Selected cases and routes](results/shared_selected.md) ·
[Raw CSV](results/shared_cases.csv)

## 8. Optional team extensions

**Fleet comparison:** keep the same v2 road graph, stocks, deadline and
closures and vary the fleet from 2 to 5 vans. Report how many vans were used,
completeness, distance and longest van time. A larger fleet can replay the
previous solution with the added vans idle. Example, `medium_evening_s11`
with Greedy: **2 vans: 32.99 km / 81.28 min** and
**3 vans: 32.02 km / 48.05 min**. Both complete. The fourth and fifth vans
can stay idle in the saved result. Show this experiment separately from the
benchmark results with their original fleets. [Fleet results](results/fleet.md)

**Optional Module 3 experiments:**

- **Whole-job exchange:** try swapping two complete pickup/drop jobs between
  vans and check both new routes. Ships as an opt-in move.
- **Equal-time comparison:** SA and Tabu start from the same Greedy plan.
  The recorded experiment uses five seeds and 0.3 seconds of initial search
  per method. The results are mixed across cases.
- **Parallel SA restarts:** same seeds and 100,000 iterations across independent
  runs. The recorded experiment averaged **9.34 s with one worker** and
  **3.36 s with four**, with identical solutions on the three tested seeds.
  These timings describe one experiment. The default browser solver uses
  the regular search settings.

[Module 3 guide](modules/3_optimization_extensions.md) ·
[Module 3 measurements](results/module3_extensions.md)

## 9. External contributions

Use an explicit slide. Fill in the team names and agreed source links before
submission. Keep the authors of the case package and visualizer separate if
they are different teams.

- **[Benchmark team]** provided the v2 cases, generator, reference baselines
  and Python evaluator.
- **[Visualizer team]** provided the map, drawing and playback controls,
  JSON inputs, and original results, allocation and route-sheet views.
- **Our project** computes plans, simulates and replans routes, exports the
  driven road IDs and reroute log, and integrates that pipeline with the
  visualizer. The case and algorithm selectors, **Solve case**, timed manual
  closure controls and **Compare 2–5 vans** connect the interface to our
  backend.

The benchmark creation bonus belongs to its authors. Identify the team’s
own extensions when explaining any bonus functionality.

## 10. Pros and Cons

Choose two or three of each for the required slide.

**Pros**

- The evaluator can validate actual road use, including capacity, deadlines
  and whether a road was open at entry.
- One prototype connects allocation, optimization and dynamic replanning.
  The case, solution and log can be saved and replayed.
- All three project solvers served all demand in the saved benchmark run.
  The fleet comparison also shows where extra vans can stay idle.

**Cons**

- SA and Tabu are heuristics. The project does not prove a global minimum
  distance or best possible stop order.
- A* optimizes leg travel time. The fastest leg can be longer in kilometres.
- Inputs are synthetic. Travel times are fixed within a period. Replaying a
  case does not forecast real scooter demand.
- The submission format lacks waiting and intersection endpoints. The report
  identifies final travel outside the evaluator’s station-to-station replay.

## 11. Future Work and source

Choose two or three concrete follow-ups for the required **Future Work** slide.

- **Measure optimality gaps:** solve tiny cases exactly to compare the
  heuristic route against a known optimum. Keep larger cases for speed tests.
- **Use time and distance jointly:** test fast and short alternative paths per
  leg and choose between them under the case deadline.
- **Validate with measured inputs:** estimate real travel times and station
  demand by period. Measure complete runs, distance and longest van time on
  observations outside the training sample.
- **Improve event modelling:** extend the case and replay format for waiting,
  road reopenings and routes ending at intersections.

Include the approved source repository link in the exported PDF. Confirm the
course acceptance of your hosting choice and the visibility timing in the
[submission checklist](submission_checklist.md).
