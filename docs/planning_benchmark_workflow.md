# How planning and benchmarks work

The project distributes scooters across stations with target stock levels. The planner decides how many scooters to pick up and drop off, how to assign stops to vans, and which roads to take. The simulator executes the plan as closures occur. The official evaluator then replays the exported solution and computes the metrics. [Benchmark format](benchmark_format.md)

## From scenario to plan

1. **Scenario.** A v2 JSON file defines a directed road graph, edge lengths, and travel times for four periods. The selected period determines travel times for the entire trip. Stations have current and target stock levels. Vans start empty at designated nodes and have a fixed capacity. Deadlines and closures are measured from the start of the run. [V2 adapter](../rebalancer/benchmarks/adapters/v2.py)
2. **Jobs.** The planner subtracts each station's target from its current stock. A positive difference gives the quantity available for pickup, and a negative difference gives the quantity to deliver. Greedy matches reachable station pairs and splits transfers into batches. A* precomputes the fastest available paths between the relevant nodes. [Problem setup](../rebalancer/planning/problem.py) · [Greedy](../rebalancer/planning/greedy.py)
3. **Routes.** Greedy inserts pickups and drops into van routes, checking stop order, capacity, reachability, and the deadline. Simulated Annealing and Tabu Search can change assignments, batch sizes, and stop order. When ranking plans, the planner minimizes unmet demand first, distance second, and the last van's finish time third. [Optimization objective](../rebalancer/planning/solution.py) · [Optimization and replanning](modules/3_optimization_and_replanning.md)

## Execution and official evaluation

The simulator learns about closures when they occur. A van can finish driving along an edge it has already entered. If a closure affects the remaining route, the planner first finds a detour, then tries to improve assignments and stop order using the vans' current positions and loads and the time left. Reoptimization has its own search budget. Vans that are already idle stay put because v2 has no wait action. [Simulator](../rebalancer/simulation/engine.py) · [Reoptimization](../rebalancer/optimization/replanning.py)

In `edge_closure_detour`, the roads between `X` and `D` close at minute 1. The first van is already driving from `A` to `X`. The log records the detour decision at minute 1. The van reaches `X` at minute 2 and then continues via `C` to `D`. Its trip takes 8 minutes and covers 3.40 km. The second van drives from `B` to `D` in parallel, taking 3 minutes and covering 1.50 km. The fleet covers **4.90 km and finishes in 8 minutes**. Distance is summed across vans, and the finish time comes from the last van to finish. [Scenario](../benchmarks/cases/edge_closure_detour.json) · [Reference result](../benchmarks/reference/edge_closure_detour.json)

The exported solution lists the stops actually served and the `edge_ids` traversed on each leg. The reroute log is written separately. The official evaluator replays trips in parallel and checks edge direction, closures at entry time, stock, load, and deadlines. A run is complete when all station targets are met, all submitted stops are served, and all vans are empty. The reference Greedy submits stops without `edge_ids`, so the evaluator computes its paths. [Export](../rebalancer/benchmarks/official.py) · [Evaluator](../benchmarks/benchmark.py#L148)

## Commands

Run these commands through `python -m rebalancer`.

| Command | What it runs and reports | Files |
| --- | --- | --- |
| `plan CASE` | Plans one scenario and prints the final metrics and stops. | With `--output solution.json`, writes the solution and `solution.reroutes.json`. |
| `benchmark [CASE ...]` | Compares project methods over the specified number of seeds and includes reference baselines. | `docs/results/shared_selected.md`. |
| `suite` | Runs the methods on the corpus with one seed and summarizes results by difficulty. With `--limit N`, prints a summary for the first N cases. | A full run writes `shared_cases.csv`, `shared_summary.json`, and `shared_all_cases.md` under `docs/results/`. A limited run prints to standard output only. |
| `fleet [CASE ...]` | Compares plans for 2–5 vans on the same road graph. A larger fleet can reuse a smaller fleet's plan with the extra vans idle. | Prints a table to standard output. |

[CLI entry point](../rebalancer/__main__.py) · [Review findings](planning_benchmark_review.md)
