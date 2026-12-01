# Shared benchmark, all cases

1000 cases, one run per method and case (seed 1, effort 1), 8 parallel processes. Scores come from the official `evaluate` function, and lower is better. Runtimes are wall-clock times under parallel load. Created with `python -m rebalancer suite`.

Score = 100 x unmet target + 50 x uncollected + distance in km. Unavoidable unmet target is the lower bound from the total supply, taken from the benchmark manifest. The real minimum can be higher because of the route limits.

## All levels: 1000 cases

Mean unavoidable unmet target: 10.63

| Method | Mean score | Mean unmet | Mean uncollected | Mean distance (km) | Mean max van time (min) | Mean runtime (s) | Best or tied |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 13021.5 | 112.54 | 35.36 | 0.0 | 0.0 | 0.000 | 5 |
| Greedy (benchmark) | 4642.9 | 36.09 | 17.06 | 181.0 | 138.5 | 0.006 | 8 |
| Greedy (ours) | 3112.4 | 16.13 | 26.81 | 158.9 | 132.1 | 0.015 | 13 |
| Simulated Annealing | 2215.7 | 12.76 | 16.38 | 121.1 | 120.2 | 7.016 | 590 |
| Tabu Search | 2202.0 | 13.11 | 15.42 | 119.8 | 120.0 | 5.884 | 577 |

## Easy: 331 cases

Mean unavoidable unmet target: 0.00

| Method | Mean score | Mean unmet | Mean uncollected | Mean distance (km) | Mean max van time (min) | Mean runtime (s) | Best or tied |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 3048.3 | 26.05 | 8.87 | 0.0 | 0.0 | 0.000 | 0 |
| Greedy (benchmark) | 38.3 | 0.00 | 0.00 | 38.3 | 94.8 | 0.000 | 0 |
| Greedy (ours) | 22.6 | 0.00 | 0.00 | 22.6 | 73.0 | 0.001 | 4 |
| Simulated Annealing | 19.6 | 0.00 | 0.00 | 19.6 | 60.6 | 2.885 | 268 |
| Tabu Search | 19.6 | 0.00 | 0.00 | 19.6 | 59.8 | 2.329 | 221 |

## Medium: 330 cases

Mean unavoidable unmet target: 0.00

| Method | Mean score | Mean unmet | Mean uncollected | Mean distance (km) | Mean max van time (min) | Mean runtime (s) | Best or tied |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 9234.7 | 79.02 | 26.65 | 0.0 | 0.0 | 0.000 | 0 |
| Greedy (benchmark) | 1558.8 | 10.36 | 7.28 | 159.3 | 145.9 | 0.001 | 0 |
| Greedy (ours) | 701.0 | 0.00 | 11.75 | 113.6 | 147.2 | 0.009 | 0 |
| Simulated Annealing | 234.5 | 0.12 | 2.72 | 86.2 | 128.9 | 7.339 | 192 |
| Tabu Search | 244.6 | 0.18 | 2.78 | 87.0 | 128.8 | 6.165 | 138 |

## Hard: 330 cases

Mean unavoidable unmet target: 32.19

| Method | Mean score | Mean unmet | Mean uncollected | Mean distance (km) | Mean max van time (min) | Mean runtime (s) | Best or tied |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 27160.2 | 235.81 | 71.58 | 0.0 | 0.0 | 0.000 | 0 |
| Greedy (benchmark) | 12469.2 | 98.97 | 44.42 | 350.9 | 178.5 | 0.018 | 0 |
| Greedy (ours) | 8704.7 | 48.85 | 69.49 | 345.3 | 179.6 | 0.035 | 0 |
| Simulated Annealing | 6456.8 | 38.50 | 46.91 | 260.9 | 174.3 | 11.019 | 121 |
| Tabu Search | 6405.4 | 39.52 | 43.95 | 256.1 | 174.7 | 9.322 | 209 |

## Edge: 9 cases

Mean unavoidable unmet target: 0.33

| Method | Mean score | Mean unmet | Mean uncollected | Mean distance (km) | Mean max van time (min) | Mean runtime (s) | Best or tied |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 244.4 | 2.22 | 0.44 | 0.0 | 0.0 | 0.000 | 5 |
| Greedy (benchmark) | 113.3 | 1.11 | 0.00 | 2.2 | 6.0 | 0.000 | 8 |
| Greedy (ours) | 113.1 | 1.11 | 0.00 | 2.0 | 5.6 | 0.000 | 9 |
| Simulated Annealing | 113.1 | 1.11 | 0.00 | 2.0 | 5.6 | 0.307 | 9 |
| Tabu Search | 113.1 | 1.11 | 0.00 | 2.0 | 5.6 | 0.300 | 9 |
