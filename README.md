# Smart Rebalancing and Routing of Shared Scooters

Introduction to AI hackathon project, Innopolis University. The planner assigns
scooter pickups and deliveries to vans on the shared **benchmark v2** road
graphs. It uses A* for fastest paths, Greedy for the initial plan, and Simulated
Annealing or Tabu Search to improve it. Vans learn about closures during the
simulation. The solution contains the roads they drove as explicit `edge_ids`.

## Start the visualizer

Python 3.11 or newer is required. The server and browser work offline once the
packages are installed.

~~~bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m rebalancer serve
~~~

Open <http://127.0.0.1:8000>. The page opens the benchmark case
`edge_closure_detour`, replaying a complete run of **4.90 km in 8.00 min**
with one reroute. Choose another case and an algorithm, then select **Solve
case**. Use **Start** to play the result. Pick a road and close it during
playback to see how the planner responds. **Compare 2–5 vans** varies only the
fleet on the selected v2 case; it is a separate experiment.

The visualizer also imports **Case JSON**, **Solution JSON** and an optional
**Reroute log**. Opening `rebalancer/web/static/index.html` directly enables
offline file playback.

## Command line

~~~bash
python -m rebalancer plan edge_closure_detour --algorithm greedy --output /tmp/solution.json
python benchmarks/benchmark.py evaluate benchmarks/cases/edge_closure_detour.json /tmp/solution.json
python -m rebalancer benchmark                        # selected cases, several seeds
python -m rebalancer suite --limit 20 --effort 0.01   # quick run, no reports overwritten
python -m rebalancer suite --effort 0.01              # all 1000 cases, regenerates reports
python -m rebalancer fleet medium_evening_s11 --algorithm greedy
python -m pytest
python -m unittest discover -s benchmarks -p 'test_*.py'
~~~

The plan command writes `solution.reroutes.json` alongside the route JSON.
The batch commands report completeness, distance and maximum van time. Their
effort setting controls initial plan search iterations. The replanner has its
own iteration budget. The benchmark team's Greedy baseline delegates path
finding to the evaluator; the project solvers supply their own routes.

## Project map

- [Benchmark format and rules](docs/benchmark_format.md)
- [City graph and simulation](docs/modules/1_city_and_simulation.md)
- [Planning and benchmarks](docs/modules/2_planning_and_benchmarks.md)
- [Optimization and replanning](docs/modules/3_optimization_and_replanning.md)
- [API and visualizer](docs/modules/4_web.md)
- [Results on 1000 v2 cases](docs/results/shared_all_cases.md) and [selected cases](docs/results/shared_selected.md)
- [Defense guide](docs/defense_guide.md), [presentation notes](docs/presentation_notes.md), and [submission checklist](docs/submission_checklist.md)

The upstream v2 cases, manifest, generator and evaluator in `benchmarks/` are
copied unchanged. The benchmark test suite verifies their expected outputs
and checks every case hash. Evaluator outputs under `benchmarks/results/`
can be regenerated with `python benchmarks/benchmark.py run`.

## Contribute

This repository uses the SHA-256 object format. Start work from `main`
on a new branch. Commit related changes together and open a pull request.
Push feature branches and merge through pull requests.
