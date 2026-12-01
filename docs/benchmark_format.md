# Benchmarks and scenario formats

## Shared benchmark (used for the results)

`benchmarks/` is an unchanged copy of a package that **another team created**: 1000 cases, the
official evaluator and two baselines. Name that team on the slide about other teams. Its rules are described in [benchmarks/README.md](../benchmarks/README.md)
(in Russian). **Do not edit this folder.** Tests check the SHA-256 sum of every case.

The package says that it is synthetic, and that it is a proposed common model rather than an
official data set from the instructors.

| Topic | Rule of the shared benchmark |
| --- | --- |
| Map | Straight-line distances and 30 km/h, without roads, traffic or closures |
| Depot | All vans start there empty and must return; a visit unloads everything |
| Service time | 0.5 min per scooter for each pickup, drop-off, collection and unloading |
| Van limits | Capacity 8, 12 or 16, distance 40, 60 or 90 km, shift 120, 150 or 180 min (edge cases differ) |
| Low battery | Night cases (and one edge case) require low-battery scooters to go to the depot |
| Score | 100 x unmet target + 50 x uncollected + distance in km; lower is better |

How we use it:

- `rebalancer/benchmarks/adapters/shared.py` turns a case into a `Scenario`. Every pair of places
  is joined by one road with the straight-line length, so A* returns exactly the benchmark
  distances.
- `rebalancer/benchmarks/official.py` converts our plan into the solution format and calls the
  official `evaluate` function.
- `rebalancer/benchmarks/runner.py` compares the official numbers with our own. A difference above
  0.000001 stops the run.

**Road closures are our extension.** In the live view, you can close a link between two places.
The van then goes around through another place. The official score always belongs to the plan
without closures. The clock time is also ours: the benchmark gives only a period and a shift
length.

### Differences from the brief

The rules of a benchmark case come from its file. The brief says 2-5 vans with 10 places each and
150-200 scooters. The benchmark has vans with other capacities, and the total number of scooters
also differs (easy: 48 charged scooters, medium: 144, hard: 384, plus the low-battery ones). Some
cases have the `weekend` label. We do not change any of this, because then our scores would not be
comparable with other teams.

## Miami demo scenarios

The three files in `rebalancer/benchmarks/demo_data/` are ours and are **not** benchmarks. They show
what the shared benchmark does not have: a road graph, traffic, accidents and scripted closures.
They follow the brief: 150-200 scooters and 2-5 vans with 10 places. They also use our own
assumptions: every van has its own start, there is no return, and every stop takes 2 minutes.

Create them again (the result is always the same):

```bash
python -m rebalancer.benchmarks.generate_demo
```

### JSON format `scooter-rebalancing/1`

| Field | Meaning |
| --- | --- |
| `format` | Always `scooter-rebalancing/1` |
| `id`, `name`, `description` | Texts for people; `id` must be unique |
| `city` | `"miami"` or an object with `places`, `roads` and `van_depots` |
| `slot` | `morning`, `daytime`, `evening` or `night`; it selects the traffic |
| `start_min`, `deadline_min` | Minutes since 00:00; 07:00 on the next day is 1860 |
| `service_min` | Minutes per stop, 2 by default |
| `zones` | List of `{id, current, target}` |
| `vans` | List of `{id, start, capacity}`; capacity is 10 by default |
| `closed_roads` | Road ids that are closed from the beginning |
| `events` | List of `{at_min, road_id, action, reason}`; `at_min` counts from the start, `action` is `close` or `open` |

A custom road is `{id, a, b, name, type, km}`. It may also have `minutes_by_slot`, for example
`{"night": 4.5}`. These times replace our traffic model in the slots that they list.

## Adding another format

1. Copy `rebalancer/benchmarks/adapters/native.py`.
2. Write `matches(raw)` and `parse(raw) -> Scenario`.
3. Add the module to `ADAPTERS` in `rebalancer/benchmarks/scenario_io.py`.
4. Add a test like the ones in `tests/test_shared_benchmark.py`.

The solvers, the simulation and the interface need no changes, unless the new format brings new
rules.
