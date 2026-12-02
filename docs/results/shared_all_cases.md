# Benchmark v2 results

1000 scenarios · seed 1 · effort 0.01.

Our routes use explicit road IDs. The supplied Greedy baseline uses evaluator routing.

Mean distance and time below use complete runs. The CSV records any additional distance ending at junctions.

## All

| Method | Complete | Mean unmet | Mean complete km | Mean complete max min | Runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 1/1000 | 44.95 | 0.00 | 0.00 | 0.000 |
| Greedy (evaluator routing) | 1000/1000 | 0.00 | 101.24 | 65.71 | 0.011 |
| Greedy (ours) | 1000/1000 | 0.00 | 40.18 | 46.35 | 0.058 |
| Simulated Annealing | 1000/1000 | 0.00 | 34.98 | 41.16 | 1.265 |
| Tabu Search | 1000/1000 | 0.00 | 34.10 | 40.88 | 0.975 |

## Easy

| Method | Complete | Mean unmet | Mean complete km | Mean complete max min | Runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 0/331 | 21.98 | — | — | 0.000 |
| Greedy (evaluator routing) | 331/331 | 0.00 | 18.39 | 24.99 | 0.000 |
| Greedy (ours) | 331/331 | 0.00 | 10.10 | 18.18 | 0.001 |
| Simulated Annealing | 331/331 | 0.00 | 8.70 | 15.64 | 0.248 |
| Tabu Search | 331/331 | 0.00 | 8.84 | 16.28 | 0.191 |

## Medium

| Method | Complete | Mean unmet | Mean complete km | Mean complete max min | Runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 0/330 | 47.96 | — | — | 0.000 |
| Greedy (evaluator routing) | 330/330 | 0.00 | 71.80 | 61.83 | 0.003 |
| Greedy (ours) | 330/330 | 0.00 | 32.69 | 45.83 | 0.011 |
| Simulated Annealing | 330/330 | 0.00 | 28.30 | 38.73 | 0.891 |
| Tabu Search | 330/330 | 0.00 | 27.41 | 38.49 | 0.628 |

## Hard

| Method | Complete | Mean unmet | Mean complete km | Mean complete max min | Runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 0/330 | 65.98 | — | — | 0.000 |
| Greedy (evaluator routing) | 330/330 | 0.00 | 216.46 | 112.10 | 0.029 |
| Greedy (ours) | 330/330 | 0.00 | 78.85 | 76.23 | 0.164 |
| Simulated Annealing | 330/330 | 0.00 | 68.89 | 70.15 | 2.693 |
| Tabu Search | 330/330 | 0.00 | 66.98 | 68.91 | 2.133 |

## Edge

| Method | Complete | Mean unmet | Mean complete km | Mean complete max min | Runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 1/9 | 8.22 | 0.00 | 0.00 | 0.000 |
| Greedy (evaluator routing) | 9/9 | 0.00 | 2.96 | 5.33 | 0.000 |
| Greedy (ours) | 9/9 | 0.00 | 2.96 | 5.33 | 0.000 |
| Simulated Annealing | 9/9 | 0.00 | 2.96 | 5.33 | 0.039 |
| Tabu Search | 9/9 | 0.00 | 2.96 | 5.33 | 0.043 |
