# Defense guide

Submit `TeamName.PDF` to Moodle before **08:50 on 3 December 2026**.
Defenses start at **11:00**. Each team has 10 minutes to present, with a working
prototype demo, and 5 minutes for questions. List every member and actual
responsibility on the slides.

## Live demo

Start `python -m rebalancer serve` and open <http://127.0.0.1:8000>.
Use the default case `edge_closure_detour` with Greedy as a reproducible example.

1. Show **Complete**, **4.90 km**, **8.0 min** and one reroute. Point to the
   allocation plan and both vans' route sheets.
2. Select **Start**. At minute 1, the roads X–D close. The first van finishes
   A→X at minute 2, then drives via C to D. The second van takes B→D and
   finishes at minute 3.
3. Use **Reset**. Select the road X–C under **Road closures**, then close it.
   Show the new route or remaining deficit. **Clear added closures** restores
   the original benchmark events.
4. If time allows, choose a medium or hard benchmark case, solve it, and
   show the **Compare 2–5 vans** table. The case retains its map and deadline.

For offline playback, save the case, solution and reroute log in advance
using the commands in the [README](../README.md). Open the visualizer HTML
directly and import the three files.

## Questions to prepare

- **Why A*?** It finds the fastest available path for each leg. Its heuristic
  divides straight-line distance by the fastest effective speed on that graph.
  The van visit order is a separate optimization problem.
- **How are closures handled?** At the scheduled minute, take the closed edges
  out of future paths. A van already on a closing edge finishes it. The
  remaining plan uses the new graph, current loads, positions and time budget.
- **What do SA and Tabu add?** Both improve a Greedy plan through route and
  assignment changes. Annealing sometimes accepts a worse move. Tabu Search
  temporarily restricts recently moved jobs. Both are heuristics.
- **Which metrics can we present?** Report complete runs before kilometres and
  maximum van time. Label the reference Greedy as evaluator routing. Use the
  [results](results/shared_all_cases.md) from the exact version and effort
  shown on the slides.
- **Why compare multiple fleets?** It is a what-if on the same v2 case. Extra
  vans may stay idle, so the smaller fleet's best verified route is still
  available with a larger fleet.
