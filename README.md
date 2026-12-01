# itaihackathon

smart rebalancing and routing of shared scooters. hackathon project for Introduction to AI,
Innopolis University, fall 2026.

the system decides which van visits which zones, how many scooters it moves and which roads it
takes. if a road closes while the vans are driving, it finds a detour with A* and then plans the
remaining work of all vans again.

- **algorithms:** A*, greedy (nearest pairing and cheapest insertion), simulated annealing and tabu
  search. all of them are from the course.
- **benchmark:** all 1000 cases from the shared `benchmarks/` folder, scored by its official
  evaluator. another team created this benchmark.
- **road demo:** a simplified map of Miami with traffic, accidents and road closures.
- **extra features:** comparison of 2-5 vans, full-day simulation with customer trips, random
  accidents, and road closures on benchmark cases.

## how to run.

you need python 3.11 or newer (tested with 3.13). internet is needed only to install the packages.

```bash
python3 -m venv .venv
source .venv/bin/activate        # windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m rebalancer serve       # open http://127.0.0.1:8000
```

the application does not need node.js and works offline.

other commands:

```bash
python -m pytest                                  # all tests, about a minute
python -m rebalancer plan easy_night_s11          # allocation plan, route sheets, both metrics
python -m rebalancer plan easy_night_s11 --output solution.json
python benchmarks/benchmark.py evaluate benchmarks/cases/easy_night_s11.json solution.json
python -m rebalancer benchmark                    # 12 cases x 5 seeds, about 10 minutes
python -m rebalancer suite --limit 20             # quick check on 20 cases
python -m rebalancer suite                        # all 1000 cases, 27 minutes on an Apple M4
python -m rebalancer demo                         # Miami with closures
python -m rebalancer fleet                        # 2-5 vans
```

`benchmark`, `suite` (without `--limit`), `demo` and `fleet` replace the reports in `docs/results/`.

## project structure and roles.

| module | folders | responsibility | guide |
| --- | --- | --- | --- |
| 1 | `rebalancer/city`, `rebalancer/simulation` | map, traffic, A*, van simulation, full day | [guide 1](docs/modules/1_city_and_simulation.md) |
| 2 | `rebalancer/planning`, `rebalancer/benchmarks` | model, greedy, validation, benchmarks | [guide 2](docs/modules/2_planning_and_benchmarks.md) |
| 3 | `rebalancer/optimization` | SA, tabu search, replanning | [guide 3](docs/modules/3_optimization_and_replanning.md) |
| 4 | `rebalancer/web` | API and interface | [guide 4](docs/modules/4_web.md) |

- each guide explains the files and the ideas to defend, and lists further tasks.
- `rebalancer/core/models.py` is shared by all modules. agree on changes with everyone first.
- `benchmarks/` is an unchanged copy of the package from another team. do not edit it.
- after a change in the solvers, create all files in `docs/results/` again.

```text
case or demo file -> Scenario -> PlanningProblem (A* distances) -> Greedy -> SA or Tabu -> Plan
                                                                                   |
                                        validator and official evaluator <---------+
                                                                                   |
road closure -> Simulation -> stage 1: A* detour -> stage 2: full replan <---------+
```

## documents.

- [information for the presentation](docs/presentation_notes.md)
- [defense guide](docs/defense_guide.md)
- [submission checklist](docs/submission_checklist.md)
- [benchmarks and file formats](docs/benchmark_format.md)
- results: [all 1000 cases](docs/results/shared_all_cases.md),
  [12 selected cases with route sheets](docs/results/shared_selected.md),
  [Miami demo](docs/results/miami_demo.md), [fleet size](docs/results/fleet.md)

## how to start working.

in the terminal of your choice, go to the directory you want this repo to be in.
execute these commands:

```bash
git clone https://github.com/velvetlayering/itaihackathon.git
cd itaihackathon
git rev-parse --show-object-format
git pull
git switch main
```

if:

- the terminal prints `sha256`,
- `git pull` goes through,
- `git switch main` goes through,

you are ready to go.

## how to contribute.

do not push directly to `main`. all changes must go through a pull request. there are no restrictions on the contents of the pull requests.

first, make sure your local `main` branch is up to date:

```bash
git switch main
git pull origin main
```

create a new branch for your changes:

```bash
git switch -c your-branch-name
```

make your changes, then commit and push them:

```bash
git add .
git commit -m "describe your changes"
git push -u origin your-branch-name
```

on github, open a pull request from your branch into `main`. you can merge your own pull
request; no approval is required.

before starting another task, switch back to `main` and pull the latest changes:

```bash
git switch main
git pull origin main
```
