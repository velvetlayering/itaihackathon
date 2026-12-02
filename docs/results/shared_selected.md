# Selected benchmark v2 cases

Effort 1.0. Seeds per solver: up to 1. The reference Greedy uses the evaluator's routing.

## easy_morning_s11

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Greedy | 1/1 | 0 | 10.23 | 24.81 | 0.000 |
| Simulated Annealing | 1/1 | 0 | 6.30 | 17.79 | 1.385 |
| Tabu Search | 1/1 | 0 | 6.30 | 17.79 | 1.154 |

### Reference baselines

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 0/1 | 22 | 0.00 | 0.00 | 0.000 |
| Greedy (evaluator routing) | 1/1 | 0 | 22.25 | 35.23 | 0.000 |

Complete: yes
Unmet target: 0
Metric 1, max van time: 17.79 min
Metric 2, total distance: 6.30 km
Reroutes: 1

### Allocation

| Van | Stations in order |
| --- | --- |
| v0 | Idle |
| v1 | s003 → s000 → s004 → s005 → s001 → s002 → s006 |

### v1 · 6.30 km · 17.79 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s003 | 8 | 0 | Already at station | 0.00 | 8 |
| s000 | 0 | 8 | n004_n005 (1.81 min) → n005_n001 (2.92 min) | 4.73 | 0 |
| s004 | 3 | 0 | n001_n005 (2.42 min) | 7.15 | 3 |
| s005 | 7 | 0 | n005_n006 (2.96 min) | 10.11 | 10 |
| s001 | 0 | 9 | n006_n002 (2.85 min) | 12.96 | 1 |
| s002 | 4 | 0 | n002_n003 (2.75 min) | 15.71 | 5 |
| s006 | 0 | 5 | n003_n007 (2.08 min) | 17.79 | 0 |

## easy_daytime_s11

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Greedy | 1/1 | 0 | 12.50 | 15.99 | 0.001 |
| Simulated Annealing | 1/1 | 0 | 7.82 | 11.13 | 1.145 |
| Tabu Search | 1/1 | 0 | 7.82 | 11.13 | 1.124 |

### Reference baselines

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 0/1 | 22 | 0.00 | 0.00 | 0.000 |
| Greedy (evaluator routing) | 1/1 | 0 | 18.30 | 22.96 | 0.000 |

Complete: yes
Unmet target: 0
Metric 1, max van time: 11.13 min
Metric 2, total distance: 7.82 km
Reroutes: 1

### Allocation

| Van | Stations in order |
| --- | --- |
| v0 | s004 → s001 → s000 → s005 |
| v1 | s006 → s002 → s003 |

### v0 · 5.40 km · 11.13 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s004 | 4 | 0 | n005_n004 (1.97 min) | 1.97 | 4 |
| s001 | 0 | 3 | n004_n000 (1.52 min) → n000_n001 (2.05 min) | 5.54 | 1 |
| s000 | 8 | 0 | n001_n000 (1.73 min) | 7.27 | 9 |
| s005 | 0 | 9 | n000_n001 (2.05 min) → n001_n005 (1.81 min) | 11.13 | 0 |

### v1 · 2.42 km · 5.21 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s006 | 5 | 0 | n007_n006 (1.30 min) | 1.30 | 5 |
| s002 | 5 | 0 | n006_n002 (1.81 min) | 3.11 | 10 |
| s003 | 0 | 10 | n002_n003 (2.10 min) | 5.21 | 0 |

## easy_evening_s11

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Greedy | 1/1 | 0 | 8.14 | 20.71 | 0.000 |
| Simulated Annealing | 1/1 | 0 | 7.37 | 18.20 | 1.111 |
| Tabu Search | 1/1 | 0 | 7.37 | 18.20 | 0.925 |

### Reference baselines

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 0/1 | 22 | 0.00 | 0.00 | 0.000 |
| Greedy (evaluator routing) | 1/1 | 0 | 19.80 | 38.12 | 0.000 |

Complete: yes
Unmet target: 0
Metric 1, max van time: 18.20 min
Metric 2, total distance: 7.37 km
Reroutes: 0

### Allocation

| Van | Stations in order |
| --- | --- |
| v0 | s002 → s005 → s004 → s000 → s001 → s000 |
| v1 | s003 → s006 |

### v0 · 6.39 km · 18.20 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s002 | 7 | 0 | n006_n002 (2.42 min) | 2.42 | 7 |
| s005 | 3 | 0 | n002_n006 (2.34 min) → n006_n005 (2.65 min) | 7.41 | 10 |
| s004 | 0 | 4 | n005_n004 (2.38 min) | 9.79 | 6 |
| s000 | 0 | 4 | n004_n000 (2.30 min) | 12.09 | 2 |
| s001 | 6 | 0 | n000_n001 (2.73 min) | 14.82 | 8 |
| s000 | 0 | 8 | n001_n000 (3.38 min) | 18.20 | 0 |

### v1 · 0.98 km · 3.58 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s003 | 6 | 0 | Already at station | 0.00 | 6 |
| s006 | 0 | 6 | n003_n007 (3.58 min) | 3.58 | 0 |

## easy_night_s11

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Greedy | 1/1 | 0 | 10.02 | 9.35 | 0.001 |
| Simulated Annealing | 1/1 | 0 | 8.99 | 16.43 | 1.292 |
| Tabu Search | 1/1 | 0 | 8.96 | 16.35 | 1.110 |

### Reference baselines

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 0/1 | 22 | 0.00 | 0.00 | 0.000 |
| Greedy (evaluator routing) | 1/1 | 0 | 16.69 | 15.55 | 0.000 |

Complete: yes
Unmet target: 0
Metric 1, max van time: 16.35 min
Metric 2, total distance: 8.96 km
Reroutes: 1

### Allocation

| Van | Stations in order |
| --- | --- |
| v0 | s002 → s006 → s001 → s004 → s005 → s003 → s000 |
| v1 | Idle |

### v0 · 8.96 km · 16.35 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s002 | 10 | 0 | n002_n003 (1.66 min) | 1.66 | 10 |
| s006 | 0 | 6 | n003_n007 (1.85 min) | 3.51 | 4 |
| s001 | 2 | 0 | n007_n003 (1.74 min) → n003_n002 (1.75 min) → n002_n001 (1.52 min) | 8.52 | 6 |
| s004 | 3 | 0 | n001_n005 (1.80 min) | 10.32 | 9 |
| s005 | 0 | 8 | n005_n006 (1.74 min) | 12.06 | 1 |
| s003 | 7 | 0 | n006_n005 (1.54 min) → n005_n004 (1.44 min) | 15.04 | 8 |
| s000 | 0 | 8 | n004_n000 (1.31 min) | 16.35 | 0 |

## medium_morning_s11

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Greedy | 1/1 | 0 | 33.47 | 41.00 | 0.011 |
| Simulated Annealing | 1/1 | 0 | 28.49 | 53.60 | 4.862 |
| Tabu Search | 1/1 | 0 | 23.81 | 36.78 | 3.220 |

### Reference baselines

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 0/1 | 48 | 0.00 | 0.00 | 0.000 |
| Greedy (evaluator routing) | 1/1 | 0 | 65.82 | 62.52 | 0.002 |

Complete: yes
Unmet target: 0
Metric 1, max van time: 36.78 min
Metric 2, total distance: 23.81 km
Reroutes: 1

### Allocation

| Van | Stations in order |
| --- | --- |
| v0 | s012 → s011 → s010 → s014 → s015 → s016 → s017 → s013 → s018 → s019 |
| v1 | s005 → s004 → s002 → s004 → s003 → s001 → s000 → s006 → s012 → s007 → s008 → s009 |
| v2 | Idle |

### v0 · 10.42 km · 28.68 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s012 | 10 | 0 | n013_n014 (1.72 min) | 1.72 | 10 |
| s011 | 0 | 3 | n014_n013 (2.14 min) | 3.86 | 7 |
| s010 | 0 | 6 | n013_n012 (2.33 min) | 6.19 | 1 |
| s014 | 1 | 0 | n012_n018 (2.36 min) | 8.55 | 2 |
| s015 | 3 | 0 | n018_n019 (2.11 min) | 10.66 | 5 |
| s016 | 0 | 2 | n019_n013 (2.03 min) → n013_n014 (1.72 min) → n014_n020 (2.90 min) | 17.31 | 3 |
| s017 | 3 | 0 | n020_n021 (1.66 min) | 18.97 | 6 |
| s013 | 0 | 3 | n021_n015 (2.86 min) → n015_n016 (1.97 min) | 23.80 | 3 |
| s018 | 3 | 0 | n016_n022 (3.06 min) | 26.86 | 6 |
| s019 | 0 | 6 | n022_n023 (1.82 min) | 28.68 | 0 |

### v1 · 13.39 km · 36.78 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s005 | 3 | 0 | Already at station | 0.00 | 3 |
| s004 | 0 | 3 | n005_n004 (1.57 min) | 1.57 | 0 |
| s002 | 9 | 0 | n004_n003 (1.65 min) → n003_n002 (2.60 min) | 5.82 | 9 |
| s004 | 0 | 2 | n002_n003 (2.91 min) → n003_n004 (2.05 min) | 10.78 | 7 |
| s003 | 0 | 7 | n004_n003 (1.65 min) | 12.43 | 0 |
| s001 | 3 | 0 | n003_n002 (2.60 min) → n002_n001 (2.35 min) | 17.38 | 3 |
| s000 | 6 | 0 | n001_n000 (2.62 min) | 20.00 | 9 |
| s006 | 0 | 7 | n000_n006 (2.56 min) | 22.56 | 2 |
| s012 | 3 | 0 | n006_n012 (2.47 min) → n012_n013 (1.70 min) → n013_n014 (1.72 min) | 28.45 | 5 |
| s007 | 4 | 0 | n014_n008 (3.02 min) | 31.47 | 9 |
| s008 | 0 | 5 | n008_n009 (3.43 min) | 34.90 | 4 |
| s009 | 0 | 4 | n009_n010 (1.88 min) | 36.78 | 0 |

## medium_daytime_s11

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Greedy | 1/1 | 0 | 29.02 | 31.98 | 0.002 |
| Simulated Annealing | 1/1 | 0 | 22.45 | 27.33 | 3.298 |
| Tabu Search | 1/1 | 0 | 25.38 | 23.81 | 3.014 |

### Reference baselines

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 0/1 | 48 | 0.00 | 0.00 | 0.000 |
| Greedy (evaluator routing) | 1/1 | 0 | 60.83 | 42.83 | 0.002 |

Complete: yes
Unmet target: 0
Metric 1, max van time: 27.33 min
Metric 2, total distance: 22.45 km
Reroutes: 0

### Allocation

| Van | Stations in order |
| --- | --- |
| v0 | s007 → s013 → s012 → s011 |
| v1 | s003 → s002 → s000 → s010 → s015 → s016 → s017 → s018 → s019 → s018 → s008 → s009 → s014 |
| v2 | s001 → s006 → s011 → s007 → s008 → s004 → s005 |

### v0 · 2.49 km · 4.19 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s007 | 6 | 0 | Already at station | 0.00 | 6 |
| s013 | 1 | 0 | n009_n015 (1.54 min) | 1.54 | 7 |
| s012 | 0 | 6 | n015_n014 (1.37 min) | 2.91 | 1 |
| s011 | 0 | 1 | n014_n013 (1.28 min) | 4.19 | 0 |

### v1 · 13.24 km · 27.33 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s003 | 2 | 0 | Already at station | 0.00 | 2 |
| s002 | 5 | 0 | n003_n002 (1.81 min) | 1.81 | 7 |
| s000 | 0 | 1 | n002_n001 (2.00 min) → n001_n000 (1.75 min) | 5.56 | 6 |
| s010 | 4 | 0 | n000_n006 (1.52 min) → n006_n012 (1.75 min) | 8.83 | 10 |
| s015 | 0 | 6 | n012_n018 (1.62 min) | 10.45 | 4 |
| s016 | 0 | 3 | n018_n019 (2.18 min) | 12.63 | 1 |
| s017 | 3 | 0 | n019_n020 (1.83 min) | 14.46 | 4 |
| s018 | 6 | 0 | n020_n021 (1.73 min) → n021_n022 (1.22 min) | 17.41 | 10 |
| s019 | 0 | 3 | n022_n023 (1.94 min) | 19.35 | 7 |
| s018 | 1 | 0 | n023_n022 (1.33 min) | 20.68 | 8 |
| s008 | 0 | 4 | n022_n016 (1.90 min) → n016_n010 (1.99 min) | 24.57 | 4 |
| s009 | 5 | 0 | n010_n011 (1.12 min) | 25.69 | 9 |
| s014 | 0 | 9 | n011_n017 (1.64 min) | 27.33 | 0 |

### v2 · 6.72 km · 14.32 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s001 | 6 | 0 | n000_n001 (1.30 min) | 1.30 | 6 |
| s006 | 2 | 0 | n001_n007 (1.94 min) | 3.24 | 8 |
| s011 | 0 | 7 | n007_n013 (1.74 min) | 4.98 | 1 |
| s007 | 3 | 0 | n013_n014 (1.84 min) → n014_n008 (1.50 min) → n008_n009 (1.44 min) | 9.76 | 4 |
| s008 | 0 | 2 | n009_n010 (1.62 min) | 11.38 | 2 |
| s004 | 4 | 0 | n010_n004 (1.65 min) | 13.03 | 6 |
| s005 | 0 | 6 | n004_n005 (1.29 min) | 14.32 | 0 |

## medium_evening_s11

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Greedy | 1/1 | 0 | 32.02 | 48.05 | 0.002 |
| Simulated Annealing | 1/1 | 0 | 22.95 | 46.36 | 4.622 |
| Tabu Search | 1/1 | 0 | 22.60 | 41.75 | 3.814 |

### Reference baselines

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 0/1 | 48 | 0.00 | 0.00 | 0.000 |
| Greedy (evaluator routing) | 1/1 | 0 | 64.50 | 67.68 | 0.002 |

Complete: yes
Unmet target: 0
Metric 1, max van time: 41.75 min
Metric 2, total distance: 22.60 km
Reroutes: 2

### Allocation

| Van | Stations in order |
| --- | --- |
| v0 | Idle |
| v1 | s003 → s008 → s009 → s005 → s004 → s005 → s010 → s015 → s019 → s014 → s018 → s017 → s016 |
| v2 | s006 → s001 → s000 → s002 → s007 → s013 → s018 → s013 → s012 → s011 |

### v1 · 14.13 km · 41.75 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s003 | 5 | 0 | n015_n009 (2.63 min) → n009_n003 (1.64 min) | 4.27 | 5 |
| s008 | 0 | 3 | n003_n009 (2.28 min) | 6.55 | 2 |
| s009 | 5 | 0 | n009_n010 (2.54 min) | 9.09 | 7 |
| s005 | 3 | 0 | n010_n011 (1.93 min) → n011_n005 (2.45 min) | 13.47 | 10 |
| s004 | 0 | 10 | n005_n004 (2.14 min) | 15.61 | 0 |
| s005 | 5 | 0 | n004_n005 (2.66 min) | 18.27 | 5 |
| s010 | 2 | 0 | n005_n011 (2.62 min) | 20.89 | 7 |
| s015 | 0 | 3 | n011_n017 (2.32 min) → n017_n016 (1.80 min) | 25.01 | 4 |
| s019 | 6 | 0 | n016_n022 (2.47 min) → n022_n021 (1.69 min) | 29.17 | 10 |
| s014 | 0 | 5 | n021_n015 (2.16 min) | 31.33 | 5 |
| s018 | 4 | 0 | n015_n021 (2.73 min) → n021_n020 (2.26 min) | 36.32 | 9 |
| s017 | 0 | 5 | n020_n019 (2.59 min) | 38.91 | 4 |
| s016 | 0 | 4 | n019_n018 (2.84 min) | 41.75 | 0 |

### v2 · 8.47 km · 22.86 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s006 | 4 | 0 | Already at station | 0.00 | 4 |
| s001 | 5 | 0 | n006_n000 (1.83 min) → n000_n001 (1.92 min) | 3.75 | 9 |
| s000 | 0 | 7 | n001_n000 (1.84 min) | 5.59 | 2 |
| s002 | 2 | 0 | n000_n001 (1.92 min) → n001_n002 (1.79 min) | 9.30 | 4 |
| s007 | 2 | 0 | n002_n008 (2.56 min) | 11.86 | 6 |
| s013 | 0 | 2 | n008_n014 (2.28 min) | 14.14 | 4 |
| s018 | 2 | 0 | n014_n020 (1.72 min) | 15.86 | 6 |
| s013 | 0 | 5 | n020_n014 (1.76 min) | 17.62 | 1 |
| s012 | 3 | 0 | n014_n013 (2.89 min) | 20.51 | 4 |
| s011 | 0 | 4 | n013_n012 (2.35 min) | 22.86 | 0 |

## medium_night_s11

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Greedy | 1/1 | 0 | 36.21 | 35.77 | 0.013 |
| Simulated Annealing | 1/1 | 0 | 30.04 | 32.80 | 5.574 |
| Tabu Search | 1/1 | 0 | 30.23 | 28.42 | 3.531 |

### Reference baselines

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 0/1 | 48 | 0.00 | 0.00 | 0.000 |
| Greedy (evaluator routing) | 1/1 | 0 | 88.46 | 55.89 | 0.002 |

Complete: yes
Unmet target: 0
Metric 1, max van time: 32.80 min
Metric 2, total distance: 30.04 km
Reroutes: 2

### Allocation

| Van | Stations in order |
| --- | --- |
| v0 | s001 → s002 → s007 → s012 → s018 → s017 → s015 → s010 → s011 → s005 → s001 → s000 |
| v1 | s003 → s009 → s008 → s009 → s013 → s019 → s017 → s016 → s013 → s014 → s007 → s012 → s006 → s005 → s004 |
| v2 | Idle |

### v0 · 11.59 km · 19.71 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s001 | 2 | 0 | n007_n001 (1.25 min) | 1.25 | 2 |
| s002 | 4 | 0 | n001_n002 (1.11 min) → n002_n003 (1.04 min) | 3.40 | 6 |
| s007 | 0 | 3 | n003_n009 (1.42 min) | 4.82 | 3 |
| s012 | 2 | 0 | n009_n015 (1.45 min) | 6.27 | 5 |
| s018 | 3 | 0 | n015_n021 (1.38 min) | 7.65 | 8 |
| s017 | 2 | 0 | n021_n020 (1.73 min) | 9.38 | 10 |
| s015 | 0 | 3 | n020_n019 (1.52 min) → n019_n018 (1.48 min) | 12.38 | 7 |
| s010 | 1 | 0 | n018_n012 (1.37 min) | 13.75 | 8 |
| s011 | 0 | 2 | n012_n013 (1.24 min) | 14.99 | 6 |
| s005 | 0 | 3 | n013_n007 (2.09 min) | 17.08 | 3 |
| s001 | 3 | 0 | n007_n001 (1.25 min) | 18.33 | 6 |
| s000 | 0 | 6 | n001_n000 (1.38 min) | 19.71 | 0 |

### v1 · 18.45 km · 32.80 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s003 | 3 | 0 | Already at station | 0.00 | 3 |
| s009 | 7 | 0 | n005_n011 (1.58 min) | 1.58 | 10 |
| s008 | 0 | 7 | n011_n010 (1.38 min) | 2.96 | 3 |
| s009 | 4 | 0 | n010_n011 (1.33 min) | 4.29 | 7 |
| s013 | 3 | 0 | n011_n017 (1.58 min) → n017_n016 (1.36 min) | 7.23 | 10 |
| s019 | 0 | 3 | n016_n022 (1.29 min) | 8.52 | 7 |
| s017 | 3 | 0 | n022_n021 (1.44 min) → n021_n020 (1.73 min) | 11.69 | 10 |
| s016 | 0 | 8 | n020_n019 (1.52 min) | 13.21 | 2 |
| s013 | 3 | 0 | n019_n020 (1.85 min) → n020_n021 (1.65 min) → n021_n015 (1.54 min) → n015_n016 (1.19 min) | 19.44 | 5 |
| s014 | 5 | 0 | n016_n017 (0.93 min) | 20.37 | 10 |
| s007 | 0 | 3 | n017_n016 (1.36 min) → n016_n015 (1.30 min) → n015_n009 (1.22 min) | 24.25 | 7 |
| s012 | 3 | 0 | n009_n015 (1.45 min) | 25.70 | 10 |
| s006 | 0 | 1 | n015_n009 (1.22 min) → n009_n008 (1.53 min) | 28.45 | 9 |
| s005 | 0 | 2 | n008_n007 (2.27 min) | 30.72 | 7 |
| s004 | 0 | 7 | n007_n006 (2.08 min) | 32.80 | 0 |

## hard_morning_s11

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Greedy | 1/1 | 0 | 73.97 | 82.88 | 0.235 |
| Simulated Annealing | 1/1 | 0 | 66.33 | 64.96 | 10.546 |
| Tabu Search | 1/1 | 0 | 55.30 | 87.72 | 8.719 |

### Reference baselines

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 0/1 | 66 | 0.00 | 0.00 | 0.000 |
| Greedy (evaluator routing) | 1/1 | 0 | 152.80 | 101.44 | 0.019 |

Complete: yes
Unmet target: 0
Metric 1, max van time: 87.72 min
Metric 2, total distance: 55.30 km
Reroutes: 2

### Allocation

| Van | Stations in order |
| --- | --- |
| v0 | s049 → s043 → s044 → s045 → s039 → s050 |
| v1 | s046 → s051 → s050 |
| v2 | s031 → s032 → s031 → s037 → s038 |
| v3 | s048 → s047 → s041 → s042 → s034 → s026 → s025 → s033 → s040 |
| v4 | s015 → s022 → s023 → s024 → s017 → s011 → s006 → s005 → s004 → s014 → s020 → s028 → s027 → s035 → s036 → s029 → s030 → s022 → s021 → s013 → s009 → s008 → s012 → s019 → s018 → s007 → s000 → s001 → s002 → s003 → s009 |

### v0 · 7.08 km · 18.68 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s049 | 3 | 0 | n054_n062 (1.48 min) → n062_n061 (2.44 min) → n061_n060 (2.07 min) | 5.99 | 3 |
| s043 | 4 | 0 | n060_n052 (3.11 min) | 9.10 | 7 |
| s044 | 0 | 2 | n052_n053 (2.10 min) | 11.20 | 5 |
| s045 | 0 | 3 | n053_n054 (2.22 min) | 13.42 | 2 |
| s039 | 3 | 0 | n054_n046 (2.04 min) | 15.46 | 5 |
| s050 | 0 | 5 | n046_n054 (1.74 min) → n054_n062 (1.48 min) | 18.68 | 0 |

### v1 · 1.66 km · 4.18 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s046 | 3 | 0 | Already at station | 0.00 | 3 |
| s051 | 0 | 1 | n055_n063 (2.31 min) | 2.31 | 2 |
| s050 | 0 | 2 | n063_n062 (1.87 min) | 4.18 | 0 |

### v2 · 5.24 km · 14.74 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s031 | 2 | 0 | n039_n038 (2.16 min) | 2.16 | 2 |
| s032 | 0 | 2 | n038_n039 (2.09 min) | 4.25 | 0 |
| s031 | 2 | 0 | n039_n038 (2.16 min) | 6.41 | 2 |
| s037 | 1 | 0 | n038_n037 (2.24 min) → n037_n036 (2.12 min) → n036_n044 (1.68 min) | 12.45 | 3 |
| s038 | 0 | 3 | n044_n045 (2.29 min) | 14.74 | 0 |

### v3 · 9.61 km · 28.11 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s048 | 3 | 0 | n058_n059 (3.05 min) | 3.05 | 3 |
| s047 | 1 | 0 | n059_n058 (2.73 min) → n058_n057 (2.82 min) | 8.60 | 4 |
| s041 | 3 | 0 | n057_n049 (2.24 min) | 10.84 | 7 |
| s042 | 0 | 4 | n049_n050 (2.02 min) | 12.86 | 3 |
| s034 | 0 | 3 | n050_n049 (2.64 min) → n049_n041 (2.74 min) | 18.24 | 0 |
| s026 | 1 | 0 | n041_n033 (1.91 min) | 20.15 | 1 |
| s025 | 2 | 0 | n033_n032 (2.96 min) | 23.11 | 3 |
| s033 | 0 | 2 | n032_n040 (2.99 min) | 26.10 | 1 |
| s040 | 0 | 1 | n040_n048 (2.01 min) | 28.11 | 0 |

### v4 · 31.71 km · 87.72 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s015 | 2 | 0 | n014_n013 (2.36 min) → n013_n021 (2.02 min) | 4.38 | 2 |
| s022 | 4 | 0 | n021_n029 (2.44 min) | 6.82 | 6 |
| s023 | 1 | 0 | n029_n030 (2.14 min) | 8.96 | 7 |
| s024 | 1 | 0 | n030_n031 (2.09 min) | 11.05 | 8 |
| s017 | 0 | 1 | n031_n023 (1.85 min) | 12.90 | 7 |
| s011 | 2 | 0 | n023_n015 (2.33 min) | 15.23 | 9 |
| s006 | 0 | 3 | n015_n007 (2.13 min) | 17.36 | 6 |
| s005 | 0 | 3 | n007_n006 (2.69 min) → n006_n005 (2.13 min) | 22.18 | 3 |
| s004 | 2 | 0 | n005_n004 (1.87 min) | 24.05 | 5 |
| s014 | 1 | 0 | n004_n012 (2.46 min) → n012_n020 (2.77 min) | 29.28 | 6 |
| s020 | 2 | 0 | n020_n019 (2.77 min) → n019_n027 (2.15 min) | 34.20 | 8 |
| s028 | 0 | 1 | n027_n035 (3.22 min) | 37.42 | 7 |
| s027 | 0 | 5 | n035_n034 (2.92 min) | 40.34 | 2 |
| s035 | 1 | 0 | n034_n042 (2.15 min) | 42.49 | 3 |
| s036 | 0 | 2 | n042_n043 (1.89 min) | 44.38 | 1 |
| s029 | 3 | 0 | n043_n044 (2.03 min) → n044_n036 (1.73 min) | 48.14 | 4 |
| s030 | 0 | 4 | n036_n037 (1.59 min) | 49.73 | 0 |
| s022 | 2 | 0 | n037_n029 (1.94 min) | 51.67 | 2 |
| s021 | 5 | 0 | n029_n028 (2.57 min) | 54.24 | 7 |
| s013 | 0 | 1 | n028_n027 (1.93 min) → n027_n019 (2.59 min) | 58.76 | 6 |
| s009 | 0 | 1 | n019_n011 (2.36 min) | 61.12 | 5 |
| s008 | 4 | 0 | n011_n010 (1.69 min) → n010_n009 (2.39 min) | 65.20 | 9 |
| s012 | 1 | 0 | n009_n017 (1.64 min) | 66.84 | 10 |
| s019 | 0 | 6 | n017_n025 (2.74 min) | 69.58 | 4 |
| s018 | 0 | 1 | n025_n024 (1.97 min) | 71.55 | 3 |
| s007 | 3 | 0 | n024_n016 (2.75 min) → n016_n008 (2.94 min) | 77.24 | 6 |
| s000 | 3 | 0 | n008_n000 (2.60 min) | 79.84 | 9 |
| s001 | 0 | 3 | n000_n001 (2.16 min) | 82.00 | 6 |
| s002 | 0 | 4 | n001_n002 (1.89 min) | 83.89 | 2 |
| s003 | 1 | 0 | n002_n003 (2.14 min) | 86.03 | 3 |
| s009 | 0 | 3 | n003_n011 (1.69 min) | 87.72 | 0 |

## hard_daytime_s11

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Greedy | 1/1 | 0 | 82.24 | 82.16 | 0.116 |
| Simulated Annealing | 1/1 | 0 | 71.11 | 36.77 | 10.034 |
| Tabu Search | 1/1 | 0 | 67.97 | 43.46 | 6.908 |

### Reference baselines

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 0/1 | 66 | 0.00 | 0.00 | 0.000 |
| Greedy (evaluator routing) | 1/1 | 0 | 272.74 | 114.81 | 0.020 |

Complete: yes
Unmet target: 0
Metric 1, max van time: 43.46 min
Metric 2, total distance: 67.97 km
Reroutes: 3

### Allocation

| Van | Stations in order |
| --- | --- |
| v0 | s050 → s043 → s044 → s045 → s040 → s039 → s025 → s018 → s013 → s005 → s004 |
| v1 | s015 → s008 → s007 → s014 → s006 → s027 → s028 → s020 → s021 → s029 → s021 → s022 |
| v2 | s030 → s031 → s038 → s042 → s048 → s037 → s036 → s035 → s046 → s034 → s006 → s007 → s001 → s002 |
| v3 | s016 → s023 → s022 → s009 → s010 |
| v4 | s023 → s024 → s038 → s044 → s045 → s051 → s033 → s026 → s018 → s017 → s012 → s011 → s003 |

### v0 · 14.25 km · 28.94 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s050 | 3 | 0 | n021_n029 (1.64 min) → n029_n037 (1.35 min) → n037_n045 (2.15 min) → n045_n053 (1.67 min) → n053_n061 (1.37 min) | 8.18 | 3 |
| s043 | 0 | 3 | n061_n053 (1.83 min) | 10.01 | 0 |
| s044 | 3 | 0 | n053_n054 (1.51 min) | 11.52 | 3 |
| s045 | 5 | 0 | n054_n055 (1.88 min) | 13.40 | 8 |
| s040 | 2 | 0 | n055_n047 (1.83 min) | 15.23 | 10 |
| s039 | 0 | 4 | n047_n046 (1.82 min) | 17.05 | 6 |
| s025 | 2 | 0 | n046_n038 (2.21 min) → n038_n030 (1.64 min) | 20.90 | 8 |
| s018 | 1 | 0 | n030_n031 (1.50 min) → n031_n023 (1.63 min) | 24.03 | 9 |
| s013 | 1 | 0 | n023_n015 (1.63 min) | 25.66 | 10 |
| s005 | 0 | 7 | n015_n007 (1.74 min) | 27.40 | 3 |
| s004 | 0 | 3 | n007_n006 (1.54 min) | 28.94 | 0 |

### v1 · 13.31 km · 27.53 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s015 | 1 | 0 | n003_n011 (1.15 min) → n011_n019 (1.39 min) | 2.54 | 1 |
| s008 | 2 | 0 | n019_n018 (1.54 min) → n018_n010 (1.27 min) | 5.35 | 3 |
| s007 | 0 | 2 | n010_n009 (1.36 min) | 6.71 | 1 |
| s014 | 3 | 0 | n009_n017 (2.37 min) → n017_n016 (1.50 min) | 10.58 | 4 |
| s006 | 1 | 0 | n016_n008 (1.61 min) | 12.19 | 5 |
| s027 | 0 | 3 | n008_n016 (1.54 min) → n016_n024 (2.24 min) → n024_n032 (1.73 min) | 17.70 | 2 |
| s028 | 1 | 0 | n032_n033 (1.50 min) | 19.20 | 3 |
| s020 | 0 | 2 | n033_n025 (1.85 min) | 21.05 | 1 |
| s021 | 1 | 0 | n025_n026 (1.64 min) | 22.69 | 2 |
| s029 | 0 | 2 | n026_n034 (1.28 min) | 23.97 | 0 |
| s021 | 2 | 0 | n034_n026 (1.63 min) | 25.60 | 2 |
| s022 | 0 | 2 | n026_n027 (1.93 min) | 27.53 | 0 |

### v2 · 21.30 km · 43.46 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s030 | 3 | 0 | Already at station | 0.00 | 3 |
| s031 | 0 | 2 | n036_n037 (1.32 min) | 1.32 | 1 |
| s038 | 1 | 0 | n037_n045 (2.15 min) | 3.47 | 2 |
| s042 | 3 | 0 | n045_n044 (1.37 min) → n044_n043 (1.84 min) → n043_n051 (1.39 min) | 8.07 | 5 |
| s048 | 4 | 0 | n051_n059 (2.13 min) | 10.20 | 9 |
| s037 | 0 | 1 | n059_n051 (2.01 min) → n051_n043 (1.40 min) | 13.61 | 8 |
| s036 | 0 | 1 | n043_n042 (2.04 min) | 15.65 | 7 |
| s035 | 1 | 0 | n042_n041 (1.34 min) | 16.99 | 8 |
| s046 | 1 | 0 | n041_n049 (1.33 min) → n049_n057 (1.54 min) → n057_n056 (1.39 min) | 21.25 | 9 |
| s034 | 0 | 4 | n056_n048 (1.97 min) → n048_n040 (1.96 min) | 25.18 | 5 |
| s006 | 4 | 0 | n040_n032 (2.00 min) → n032_n024 (1.62 min) → n024_n016 (1.59 min) → n016_n008 (1.61 min) | 32.00 | 9 |
| s007 | 0 | 1 | n008_n016 (1.54 min) → n016_n017 (1.47 min) → n017_n009 (2.46 min) | 37.47 | 8 |
| s001 | 0 | 3 | n009_n010 (1.28 min) → n010_n002 (1.48 min) | 40.23 | 5 |
| s002 | 0 | 5 | n002_n003 (1.75 min) → n003_n004 (1.48 min) | 43.46 | 0 |

### v3 · 4.73 km · 10.10 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s016 | 2 | 0 | n012_n020 (1.46 min) | 1.46 | 2 |
| s023 | 3 | 0 | n020_n028 (1.97 min) | 3.43 | 5 |
| s022 | 0 | 1 | n028_n027 (1.68 min) | 5.11 | 4 |
| s009 | 1 | 0 | n027_n019 (1.89 min) → n019_n011 (1.77 min) | 8.77 | 5 |
| s010 | 0 | 5 | n011_n012 (1.33 min) | 10.10 | 0 |

### v4 · 14.38 km · 30.31 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s023 | 2 | 0 | Already at station | 0.00 | 2 |
| s024 | 0 | 2 | n028_n029 (1.73 min) | 1.73 | 0 |
| s038 | 1 | 0 | n029_n037 (1.35 min) → n037_n045 (2.15 min) | 5.23 | 1 |
| s044 | 1 | 0 | n045_n053 (1.67 min) → n053_n054 (1.51 min) | 8.41 | 2 |
| s045 | 1 | 0 | n054_n055 (1.88 min) | 10.29 | 3 |
| s051 | 4 | 0 | n055_n063 (1.33 min) | 11.62 | 7 |
| s033 | 3 | 0 | n063_n055 (1.52 min) → n055_n047 (1.83 min) → n047_n039 (1.84 min) | 16.81 | 10 |
| s026 | 0 | 3 | n039_n031 (2.14 min) | 18.95 | 7 |
| s018 | 1 | 0 | n031_n023 (1.63 min) | 20.58 | 8 |
| s017 | 0 | 1 | n023_n022 (1.74 min) → n022_n021 (1.43 min) | 23.75 | 7 |
| s012 | 2 | 0 | n021_n013 (1.63 min) → n013_n014 (1.77 min) | 27.15 | 9 |
| s011 | 0 | 2 | n014_n013 (1.43 min) | 28.58 | 7 |
| s003 | 0 | 7 | n013_n005 (1.73 min) | 30.31 | 0 |

## hard_evening_s11

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Greedy | 1/1 | 0 | 87.51 | 101.32 | 0.229 |
| Simulated Annealing | 1/1 | 0 | 66.03 | 71.38 | 10.899 |
| Tabu Search | 1/1 | 0 | 63.46 | 97.70 | 10.882 |

### Reference baselines

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 0/1 | 66 | 0.00 | 0.00 | 0.000 |
| Greedy (evaluator routing) | 1/1 | 0 | 252.58 | 154.01 | 0.023 |

Complete: yes
Unmet target: 0
Metric 1, max van time: 97.70 min
Metric 2, total distance: 63.46 km
Reroutes: 2

### Allocation

| Van | Stations in order |
| --- | --- |
| v0 | s030 → s036 → s044 → s045 → s039 → s040 → s033 → s026 → s010 → s004 → s005 → s011 → s006 → s029 → s028 → s027 → s049 → s050 → s042 → s034 → s026 → s040 → s048 → s047 |
| v1 | s051 → s043 → s035 → s029 → s022 → s016 |
| v2 | s024 → s023 → s017 → s018 → s019 → s009 → s008 → s001 → s000 → s012 → s013 → s002 → s003 → s004 → s003 → s010 → s015 → s014 → s020 → s025 → s020 → s021 |
| v3 | s046 → s047 → s039 → s032 → s031 → s038 |
| v4 | Idle |

### v0 · 33.25 km · 97.70 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s030 | 2 | 0 | n041_n040 (2.38 min) | 2.38 | 2 |
| s036 | 4 | 0 | n040_n048 (1.94 min) | 4.32 | 6 |
| s044 | 1 | 0 | n048_n056 (2.36 min) | 6.68 | 7 |
| s045 | 0 | 1 | n056_n057 (1.78 min) | 8.46 | 6 |
| s039 | 1 | 0 | n057_n049 (2.55 min) → n049_n050 (2.20 min) → n050_n051 (2.10 min) | 15.31 | 7 |
| s040 | 1 | 0 | n051_n052 (2.07 min) | 17.38 | 8 |
| s033 | 2 | 0 | n052_n044 (2.35 min) | 19.73 | 10 |
| s026 | 0 | 2 | n044_n036 (2.25 min) | 21.98 | 8 |
| s010 | 1 | 0 | n036_n028 (2.89 min) → n028_n020 (3.61 min) → n020_n012 (2.49 min) | 30.97 | 9 |
| s004 | 0 | 6 | n012_n004 (1.97 min) → n004_n005 (2.58 min) | 35.52 | 3 |
| s005 | 4 | 0 | n005_n006 (1.90 min) | 37.42 | 7 |
| s011 | 0 | 3 | n006_n014 (2.25 min) | 39.67 | 4 |
| s006 | 0 | 2 | n014_n015 (2.83 min) → n015_n007 (2.01 min) | 44.51 | 2 |
| s029 | 2 | 0 | n007_n015 (1.84 min) → n015_n023 (2.78 min) → n023_n031 (3.03 min) → n031_n039 (2.35 min) | 54.51 | 4 |
| s028 | 1 | 0 | n039_n038 (2.08 min) | 56.59 | 5 |
| s027 | 0 | 1 | n038_n037 (2.23 min) | 58.82 | 4 |
| s049 | 4 | 0 | n037_n045 (1.78 min) → n045_n053 (2.83 min) → n053_n061 (2.46 min) | 65.89 | 8 |
| s050 | 0 | 2 | n061_n053 (2.94 min) → n053_n054 (3.44 min) → n054_n062 (2.56 min) | 74.83 | 6 |
| s042 | 2 | 0 | n062_n054 (3.43 min) | 78.26 | 8 |
| s034 | 0 | 2 | n054_n046 (2.81 min) → n046_n045 (2.27 min) | 83.34 | 6 |
| s026 | 0 | 2 | n045_n037 (1.67 min) → n037_n036 (1.88 min) | 86.89 | 4 |
| s040 | 4 | 0 | n036_n044 (2.65 min) → n044_n052 (2.01 min) | 91.55 | 8 |
| s048 | 0 | 6 | n052_n060 (3.58 min) | 95.13 | 2 |
| s047 | 0 | 2 | n060_n059 (2.57 min) | 97.70 | 0 |

### v1 · 5.31 km · 14.51 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s051 | 2 | 0 | n055_n063 (1.84 min) | 1.84 | 2 |
| s043 | 0 | 2 | n063_n055 (2.16 min) | 4.00 | 0 |
| s035 | 2 | 0 | n055_n047 (1.77 min) | 5.77 | 2 |
| s029 | 2 | 0 | n047_n039 (2.87 min) | 8.64 | 4 |
| s022 | 1 | 0 | n039_n031 (2.18 min) | 10.82 | 5 |
| s016 | 0 | 5 | n031_n030 (1.59 min) → n030_n022 (2.10 min) | 14.51 | 0 |

### v2 · 20.82 km · 63.42 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s024 | 2 | 0 | Already at station | 0.00 | 2 |
| s023 | 3 | 0 | n033_n032 (2.17 min) | 2.17 | 5 |
| s017 | 0 | 1 | n032_n024 (2.33 min) | 4.50 | 4 |
| s018 | 3 | 0 | n024_n025 (2.57 min) | 7.07 | 7 |
| s019 | 0 | 2 | n025_n026 (2.58 min) | 9.65 | 5 |
| s009 | 2 | 0 | n026_n018 (2.57 min) → n018_n010 (1.91 min) | 14.13 | 7 |
| s008 | 3 | 0 | n010_n009 (2.80 min) | 16.93 | 10 |
| s001 | 0 | 1 | n009_n001 (2.28 min) | 19.21 | 9 |
| s000 | 0 | 4 | n001_n000 (2.43 min) | 21.64 | 5 |
| s012 | 4 | 0 | n000_n008 (2.14 min) → n008_n016 (2.36 min) | 26.14 | 9 |
| s013 | 1 | 0 | n016_n017 (2.35 min) | 28.49 | 10 |
| s002 | 0 | 1 | n017_n009 (1.77 min) → n009_n001 (2.28 min) → n001_n002 (2.29 min) → n002_n003 (2.28 min) | 37.11 | 9 |
| s003 | 0 | 1 | n003_n004 (3.45 min) | 40.56 | 8 |
| s004 | 0 | 3 | n004_n005 (2.58 min) | 43.14 | 5 |
| s003 | 0 | 2 | n005_n004 (2.07 min) | 45.21 | 3 |
| s010 | 1 | 0 | n004_n012 (2.53 min) | 47.74 | 4 |
| s015 | 0 | 1 | n012_n020 (2.08 min) | 49.82 | 3 |
| s014 | 3 | 0 | n020_n019 (2.25 min) | 52.07 | 6 |
| s020 | 0 | 6 | n019_n027 (2.23 min) | 54.30 | 0 |
| s025 | 5 | 0 | n027_n035 (2.98 min) | 57.28 | 5 |
| s020 | 0 | 2 | n035_n027 (3.21 min) | 60.49 | 3 |
| s021 | 0 | 3 | n027_n028 (2.93 min) | 63.42 | 0 |

### v3 · 4.08 km · 11.91 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s046 | 1 | 0 | Already at station | 0.00 | 1 |
| s047 | 0 | 1 | n058_n059 (1.92 min) | 1.92 | 0 |
| s039 | 1 | 0 | n059_n051 (3.46 min) | 5.38 | 1 |
| s032 | 1 | 0 | n051_n043 (2.21 min) | 7.59 | 2 |
| s031 | 0 | 1 | n043_n042 (2.42 min) | 10.01 | 1 |
| s038 | 0 | 1 | n042_n050 (1.90 min) | 11.91 | 0 |

## hard_night_s11

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Greedy | 1/1 | 0 | 83.43 | 41.87 | 0.083 |
| Simulated Annealing | 1/1 | 0 | 63.85 | 37.65 | 8.275 |
| Tabu Search | 1/1 | 0 | 65.50 | 38.25 | 6.453 |

### Reference baselines

| Method | Complete runs | Best unmet | Best km | Best max min | Mean runtime (s) |
| --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 0/1 | 66 | 0.00 | 0.00 | 0.000 |
| Greedy (evaluator routing) | 1/1 | 0 | 259.67 | 98.13 | 0.022 |

Complete: yes
Unmet target: 0
Metric 1, max van time: 37.65 min
Metric 2, total distance: 63.85 km
Reroutes: 1

### Allocation

| Van | Stations in order |
| --- | --- |
| v0 | s001 → s000 → s006 → s007 → s009 → s016 → s017 → s023 → s024 → s019 → s012 → s005 → s011 → s010 → s030 → s044 → s049 |
| v1 | s041 → s034 → s027 → s026 → s020 → s014 → s008 → s007 → s006 → s013 → s040 → s046 → s047 → s034 → s037 → s038 |
| v2 | s002 → s003 → s004 → s005 |
| v3 | s048 → s042 → s028 → s029 → s015 → s022 → s036 → s044 |
| v4 | s031 → s032 → s025 → s039 → s045 → s051 → s049 |

### v0 · 22.13 km · 37.65 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s001 | 2 | 0 | n003_n002 (1.31 min) → n002_n001 (1.65 min) | 2.96 | 2 |
| s000 | 4 | 0 | n001_n000 (1.75 min) | 4.71 | 6 |
| s006 | 2 | 0 | n000_n008 (1.61 min) | 6.32 | 8 |
| s007 | 0 | 1 | n008_n009 (1.30 min) | 7.62 | 7 |
| s009 | 1 | 0 | n009_n010 (1.65 min) → n010_n011 (1.36 min) | 10.63 | 8 |
| s016 | 2 | 0 | n011_n012 (1.44 min) → n012_n020 (1.47 min) | 13.54 | 10 |
| s017 | 0 | 4 | n020_n021 (1.11 min) | 14.65 | 6 |
| s023 | 2 | 0 | n021_n029 (1.40 min) | 16.05 | 8 |
| s024 | 0 | 3 | n029_n030 (1.29 min) | 17.34 | 5 |
| s019 | 1 | 0 | n030_n022 (1.50 min) → n022_n023 (1.60 min) | 20.44 | 6 |
| s012 | 1 | 0 | n023_n015 (1.34 min) | 21.78 | 7 |
| s005 | 0 | 3 | n015_n007 (1.40 min) | 23.18 | 4 |
| s011 | 0 | 1 | n007_n015 (1.30 min) → n015_n014 (1.88 min) | 26.36 | 3 |
| s010 | 3 | 0 | n014_n013 (1.23 min) | 27.59 | 6 |
| s030 | 1 | 0 | n013_n021 (1.22 min) → n021_n029 (1.40 min) → n029_n037 (1.22 min) | 31.43 | 7 |
| s044 | 0 | 4 | n037_n045 (1.21 min) → n045_n053 (1.06 min) → n053_n052 (1.36 min) | 35.06 | 3 |
| s049 | 0 | 3 | n052_n060 (1.35 min) → n060_n061 (1.24 min) | 37.65 | 0 |

### v1 · 21.40 km · 36.39 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s041 | 3 | 0 | Already at station | 0.00 | 3 |
| s034 | 0 | 2 | n049_n041 (1.09 min) | 1.09 | 1 |
| s027 | 2 | 0 | n041_n033 (1.46 min) | 2.55 | 3 |
| s026 | 2 | 0 | n033_n032 (1.29 min) | 3.84 | 5 |
| s020 | 0 | 4 | n032_n024 (1.44 min) → n024_n025 (1.21 min) | 6.49 | 1 |
| s014 | 1 | 0 | n025_n017 (1.05 min) → n017_n009 (1.27 min) → n009_n010 (1.65 min) → n010_n018 (1.80 min) | 12.26 | 2 |
| s008 | 3 | 0 | n018_n010 (1.55 min) | 13.81 | 5 |
| s007 | 0 | 1 | n010_n009 (1.64 min) | 15.45 | 4 |
| s006 | 2 | 0 | n009_n008 (1.24 min) | 16.69 | 6 |
| s013 | 2 | 0 | n008_n016 (1.02 min) | 17.71 | 8 |
| s040 | 0 | 5 | n016_n024 (1.37 min) → n024_n032 (1.59 min) → n032_n040 (1.70 min) → n040_n048 (1.49 min) | 23.86 | 3 |
| s046 | 0 | 1 | n048_n056 (1.47 min) | 25.33 | 2 |
| s047 | 5 | 0 | n056_n057 (1.23 min) | 26.56 | 7 |
| s034 | 0 | 1 | n057_n049 (1.41 min) → n049_n041 (1.09 min) | 29.06 | 6 |
| s037 | 0 | 5 | n041_n042 (1.36 min) → n042_n043 (1.43 min) → n043_n044 (1.29 min) → n044_n045 (1.39 min) | 34.53 | 1 |
| s038 | 0 | 1 | n045_n046 (1.86 min) | 36.39 | 0 |

### v2 · 3.25 km · 5.59 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s002 | 4 | 0 | n005_n004 (1.11 min) | 1.11 | 4 |
| s003 | 2 | 0 | n004_n005 (0.99 min) | 2.10 | 6 |
| s004 | 0 | 5 | n005_n006 (1.73 min) | 3.83 | 1 |
| s005 | 0 | 1 | n006_n007 (1.76 min) | 5.59 | 0 |

### v3 · 10.23 km · 17.23 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s048 | 1 | 0 | Already at station | 0.00 | 1 |
| s042 | 0 | 1 | n059_n051 (1.28 min) → n051_n050 (1.27 min) | 2.55 | 0 |
| s028 | 2 | 0 | n050_n042 (1.54 min) → n042_n034 (1.38 min) | 5.47 | 2 |
| s029 | 0 | 2 | n034_n035 (1.95 min) | 7.42 | 0 |
| s015 | 4 | 0 | n035_n027 (1.74 min) → n027_n019 (0.97 min) | 10.13 | 4 |
| s022 | 4 | 0 | n019_n027 (1.28 min) → n027_n028 (1.38 min) | 12.79 | 8 |
| s036 | 0 | 6 | n028_n036 (0.95 min) → n036_n044 (2.05 min) | 15.79 | 2 |
| s044 | 0 | 2 | n044_n052 (1.44 min) | 17.23 | 0 |

### v4 · 6.84 km · 11.77 min

| Station | Pickup | Drop | Roads (time) | Arrival (min) | Load |
| --- | --- | --- | --- | --- | --- |
| s031 | 2 | 0 | Already at station | 0.00 | 2 |
| s032 | 3 | 0 | n038_n039 (1.68 min) | 1.68 | 5 |
| s025 | 4 | 0 | n039_n031 (1.59 min) | 3.27 | 9 |
| s039 | 1 | 0 | n031_n039 (1.43 min) → n039_n047 (1.11 min) | 5.81 | 10 |
| s045 | 0 | 5 | n047_n055 (1.82 min) | 7.63 | 5 |
| s051 | 0 | 2 | n055_n063 (1.49 min) | 9.12 | 3 |
| s049 | 0 | 3 | n063_n062 (1.29 min) → n062_n061 (1.36 min) | 11.77 | 0 |
