# Module 2: planning model and benchmarks

**Folders:** `rebalancer/planning/`, `rebalancer/benchmarks/`, command line in
`rebalancer/__main__.py`
**Tests:** `tests/test_planning.py`, `tests/test_benchmarks.py`, `tests/test_shared_benchmark.py`
**Course topics:** week 5 (greedy algorithms), tutorial 6 (cheapest insertion), week 10 (direct and
indirect representation)

## What it does

| File | Purpose |
| --- | --- |
| `planning/problem.py` | Vans, imbalance, limits and a table of distances from A* |
| `planning/solution.py` | Jobs, tokens, route checks, cost, readable plan, reasons |
| `planning/greedy.py` | Nearest pairing and cheapest insertion |
| `planning/validator.py` | Independent check of a finished plan |
| `benchmarks/adapters/` | Our JSON format and the shared benchmark |
| `benchmarks/official.py` | Official evaluator and baselines |
| `benchmarks/runner.py` | Several seeds, checks, fleet comparison |
| `benchmarks/suite.py` | All 1000 cases in parallel processes |
| `benchmarks/report.py` | Markdown tables, allocation plans and route sheets |
| `benchmarks/generate_demo.py` | Miami demo scenarios |

## What you must be able to explain

1. **Job.** "Take `qty` scooters from `source` to `target`." The route stores `+id` for the pickup
   and `-id` for the drop-off. Neighbouring tokens at one place become one stop.
   Example: `(+1, +2, -1, -2)` with jobs `A to C, 3` and `B to C, 4` means: A +3, B +4, C -7.
2. **Why jobs.** The totals per zone stay correct after every move. Only order, capacity, limits and
   reachability have to be checked. This is an indirect representation: the tokens are the
   genotype and the route is the phenotype.
3. **Split visits.** A zone may have many jobs in many vans, so an imbalance above the capacity is
   not a problem.
4. **Goal.** Cost = M x missing + C x uncollected + km. Equal cost: the shorter maximum van time wins.
   - Miami: M = 1000, so one missing scooter costs more than any realistic detour. In practice this
     means: first move everything, then save distance, then time.
   - Shared benchmark: M = 100 and C = 50 from the case file. The cost is the official score.
5. **Time and distance.** On one leg, A* looks for the fastest path. The optimiser then minimises
   the total length of these paths. In the shared benchmark, both give the direct link.
6. **Greedy.** Step 1 joins the nearest surplus and deficit. Step 2 inserts each job where it adds
   the least distance. Earlier choices are never changed, which explains the weaker results.
7. **Depot rules.** A `collect` job brings low-battery scooters to the depot. A depot visit unloads
   everything, so charged scooters for another zone must not be on board at that moment. The
   return is added to every route automatically.
8. **Two independent checks.** `validate_plan` does not use the scoring code of the solvers. For the
   shared benchmark, the official `evaluate` must also give the same numbers.
9. **Reasons for unserved scooters:** `unreachable`, `no_counterpart`, `limits`, `on_board`.
   `limits` means that our search found no way. It is not a proof that no way exists.

## Commands

```bash
python -m rebalancer plan easy_night_s11 --algorithm tabu
python -m rebalancer plan easy_night_s11 --output solution.json   # shared solution format
python -m rebalancer benchmark            # 12 cases x 5 seeds
python -m rebalancer suite                # all 1000 cases
python -m rebalancer suite --limit 20     # quick check, saves nothing
python -m rebalancer demo                 # Miami with closures
python -m rebalancer fleet                # 2-5 vans
```

## Ideas for further work

- [ ] Lower bounds for the distance, to estimate how far a plan is from the optimum
- [ ] A better pairing step that looks at all zones at once
- [ ] Greedy insertion that compares jobs by saved penalty per minute (useful for night cases)
- [ ] Charts for the results of all cases

Run `python -m pytest tests/test_planning.py tests/test_benchmarks.py tests/test_shared_benchmark.py`
after every change. After a solver change, all results in `docs/results/` must be created again.
