# Module 3: optimization and replanning

**Folder:** `rebalancer/optimization/`
**Tests:** `tests/test_optimization.py`, and the move and encoding tests in
`tests/test_shared_benchmark.py`
**Course topics:** weeks 5 and 6, tutorial 6 (hill climbing, random restarts, Simulated Annealing,
exploration and exploitation, Tabu Search)

## What it does

| File | Purpose |
| --- | --- |
| `neighbourhood.py` | Random moves shared by SA and Tabu |
| `annealing.py` | Simulated Annealing with random restarts |
| `tabu.py` | Tabu Search with aspiration and kicks |
| `replanning.py` | Detour first, then a full replan |
| `solver.py` | One entry point for all algorithms |

## What you must be able to explain

1. **Moves.** Every neighbour is checked. A neighbour that breaks a rule is rejected.

   | Move | Weight | What it changes |
   | --- | ---: | --- |
   | `move_job` | 28 | A job goes to random positions of any van |
   | `swap_targets` | 22 | Two jobs exchange their drop-off zones |
   | `move_block` | 20 | A part of a route moves and may be reversed (2-opt idea) |
   | `move_token` | 18 | One pickup or drop-off moves |
   | `merge_jobs` | 10 | Two equal connections become one job |
   | `rebuild_zone` | 4 | Up to 3 jobs of a zone are removed and inserted greedily |
   | `split_job` | 1 | A job is cut in two (split visits) |

   Two more moves are tried separately: `serve_unassigned` (5%, only while some jobs are not
   assigned) and `use_other_zone` (2%, useful when surplus and deficit differ).
2. **Simulated Annealing.** A better plan is always accepted. A worse one is accepted with
   probability `exp(-delta / T)`. `T` falls geometrically from 2.5 to 0.03. The unit is the same as in
   the cost: kilometres. 100,000 iterations are shared between 4 independent runs.
3. **Tabu Search.** 1,500 iterations with 60 random candidates each. The best allowed candidate is
   taken, even if it is worse. The jobs it touched are tabu for 3 iterations. **Aspiration:** a tabu
   move is allowed if it gives a new best plan. After 100 iterations without a new best, the search
   returns to the best plan and makes 12 random moves (a kick).
4. **Why the kick and equal-cost moves matter.** Our tests compare SA and Tabu with the exact optimum
   on small tasks. The first version of Tabu found it in 14 of 24 runs. Equal-cost moves and a kick
   of 4 moves raised this to 24 of 24. One more task had its optimum far from the start, and
   Tabu found it in only 4 of 10 runs. With a kick of 12 moves, all 80 runs on 8 tasks (including
   this one) reached the optimum. This shows how the search works on these tasks. It is not
   a guarantee for large tasks.
5. **Why splits are rare.** At high temperatures, frequent splits created many tiny jobs. The search
   became slower and the plans longer.
6. **How the parameters were chosen.** We used separate random Miami tasks, not the shared benchmark.
   Its cases were used only for checks and final results, so the parameters are not fitted to them.
7. **Replanning, stage 1.** The problem starts from the real state of each van: position, load,
   remaining time and distance. The stops stay the same and A* finds new paths. Stops change
   only if the old plan has become impossible.
8. **Replanning, stage 2.** The optimiser looks at the rest of the work of **all** vans, with 30% of
   the normal iterations. It starts from the best of three plans: the detour, the detour with extra
   work and a new Greedy plan. The result is used only if its cost is lower, or if the cost is
   equal and the maximum van time is shorter.
9. **Repeatability.** Iterations are counted instead of seconds. The same input, seed, code and Python
   version give the same plan on a slower computer, only later.

## Limits to say openly

- SA and Tabu do not guarantee the optimum.
- One seed can be unlucky, so the report shows the mean and standard deviation over 5 seeds.
- With the large penalties for missing scooters, SA almost never accepts a plan that serves fewer
  scooters. This can make it harder to leave a local optimum in overloaded night cases.

## Ideas for further work

- [ ] A temperature that depends on the size of the task
- [ ] A move that exchanges a low-battery job with a transfer job (night cases)
- [ ] Genetic Algorithm or Ant Colony Optimization as another method for comparison
- [ ] Parallel SA runs (the lecture calls SA trivially parallel)
- [ ] A fair comparison of SA and Tabu with the same time limit

Run `python -m pytest tests/test_optimization.py tests/test_shared_benchmark.py` after every change,
then create all results again.
