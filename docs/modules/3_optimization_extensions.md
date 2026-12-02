# Optional Module 3 extensions

These settings are opt-in. Existing solver and web calls keep the upstream defaults.

## Parallel SA restarts

`parallel_annealing` divides the iteration budget between independent restarts.
Seeds are chosen before the workers start. One and four workers execute the same
restart seeds and return the same plan when no time limit is used.
Process startup can outweigh the benefit for small tasks.

```bash
python -m rebalancer.optimization.parallel medium_night_s11 --workers 4 --iterations 100000 --seed 1
```

Use the main guard in custom Python scripts on Windows. The reported runtime
includes worker startup and Greedy construction; the parallel search deadline
starts after Greedy has been built. A timed run has a soft deadline and can
finish late while a move or worker is finishing.

## Whole-job exchange

`AnnealingParams(job_exchange=True)` and `TabuParams(job_exchange=True)` enable
an extra exchange attempt with probability 3%. Two assigned jobs on different
vans trade their pickup and drop-off positions. Quantities and zone totals stay
unchanged. Jobs already on board stay with their van. The existing route checker
rejects invalid capacity, precedence, reachability and deadline combinations.

Benchmark v2 removed separate low-battery collection jobs. This general exchange
replaces the former collection/transfer exchange; it works with the v2 job model.

```python
from rebalancer.optimization.annealing import AnnealingParams
from rebalancer.optimization.solver import solve

params = AnnealingParams(job_exchange=True)
plan = solve(problem, 'sa', seed=1, annealing_params=params, sa_workers=4)
```

`reoptimise` accepts the same optional parameters. Its existing detour fallback
and rules for actual van positions and onboard loads remain in place.

## Equal-time comparison

```bash
python -m rebalancer.optimization.comparison medium_night_s11 --seconds 1 --seeds 1 2 3 4 5 --job-exchange --output comparison.json
```

SA and Tabu use the same Greedy starting plan. Their order alternates per seed.
Each search has a fresh timer. Plan construction and validation are outside that
timer. SA cools over elapsed time; Tabu checks the deadline between candidates.
The limit is soft because a move in progress is allowed to finish.

Results report missing scooters, distance, completion and makespan instead of
the score removed by benchmark v2. Plans pass the independent validator, then
the simulator and official evaluator replay their actual road paths. Replay
uses the same Greedy replanning policy for both algorithms, outside search time.
Timed results depend on machine load; fixed-iteration results are repeatable.

## Checks and measurements

See [local measurements](../results/module3_extensions.md) and
[raw results](../results/module3_extensions.json). These are small experiments,
not evidence that job exchange improves every case. Benchmark inputs are unchanged.

```bash
python -m pytest tests
```
