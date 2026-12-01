# Shared benchmark, selected cases

5 seeds per algorithm. Scores come from the official `evaluate` function, and lower is better. Score = 100 x unmet target + 50 x uncollected + km. Created with `python -m rebalancer benchmark`.

## easy_morning_s11

Shared benchmark, easy: 8 stations, 2 vans, straight-line distances and one depot. 24 scooters are missing in deficit zones.

| Method | Runs | Official score, best | Official score, mean ± std | Unmet (best run) | Uncollected (best run) | Distance, best run (km) | Max van time, best run (min) | Runtime, mean (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 1 | 2400.0 | 2400.0 ± 0.0 | 24 | 0 | 0.0 | 0.0 | 0.00 |
| Greedy (benchmark) | 1 | 36.2 | 36.2 ± 0.0 | 0 | 0 | 36.2 | 96.4 | 0.00 |
| Greedy | 1 | 21.2 | 21.2 ± 0.0 | 0 | 0 | 21.2 | 66.4 | 0.00 |
| Simulated Annealing | 5 | 16.5 | 16.5 ± 0.0 | 0 | 0 | 16.5 | 57.0 | 1.67 |
| Tabu Search | 5 | 16.5 | 16.5 ± 0.0 | 0 | 0 | 16.5 | 57.0 | 1.34 |

### Best plan (Simulated Annealing)

All imbalances are resolved.

| Van | Zones | Scooters picked up |
| --- | --- | --- |
| v0 | s002 (business), s004 (residential), s003 (leisure), s001 (transit), s007 (leisure), s006 (business), s000 (residential), s005 (transit) | 24 |
| v1 | No work | 0 |

#### v0: starts at Depot, 16.5 km, 57.0 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | s002 (business) | Pick up 6 | Depot > s002 (business) | 2.7 | 1.3 | 07:03 | 6 |
| 2 | s004 (residential) | Drop off 4 | s002 (business) > s004 (residential) | 4.7 | 2.4 | 07:10 | 2 |
| 3 | s003 (leisure) | Drop off 1 | s004 (residential) > s003 (leisure) | 1.5 | 0.8 | 07:14 | 1 |
| 4 | s001 (transit) | Pick up 1 | s003 (leisure) > s001 (transit) | 5.5 | 2.8 | 07:20 | 2 |
| 5 | s007 (leisure) | Pick up 2 | s001 (transit) > s007 (leisure) | 1.4 | 0.7 | 07:22 | 4 |
| 6 | s006 (business) | Pick up 2 | s007 (leisure) > s006 (business) | 4.8 | 2.4 | 07:28 | 6 |
| 7 | s000 (residential) | Drop off 6 | s006 (business) > s000 (residential) | 0.8 | 0.4 | 07:29 | 0 |
| 8 | s006 (business) | Pick up 8 | s000 (residential) > s006 (business) | 0.8 | 0.4 | 07:33 | 8 |
| 9 | s000 (residential) | Drop off 8 | s006 (business) > s000 (residential) | 0.8 | 0.4 | 07:38 | 0 |
| 10 | s002 (business) | Pick up 5 | s000 (residential) > s002 (business) | 3.4 | 1.7 | 07:45 | 5 |
| 11 | s005 (transit) | Drop off 5 | s002 (business) > s005 (transit) | 3.4 | 1.7 | 07:51 | 0 |
| 12 | Depot | Return | s005 (transit) > Depot | 3.2 | 1.6 | 07:57 | 0 |

#### v1: starts at Depot, 0.0 km, 0.0 min

This van has no work.


## easy_daytime_s11

Shared benchmark, easy: 8 stations, 2 vans, straight-line distances and one depot. 35 scooters are missing in deficit zones.

| Method | Runs | Official score, best | Official score, mean ± std | Unmet (best run) | Uncollected (best run) | Distance, best run (km) | Max van time, best run (min) | Runtime, mean (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 1 | 3500.0 | 3500.0 ± 0.0 | 35 | 0 | 0.0 | 0.0 | 0.00 |
| Greedy (benchmark) | 1 | 42.4 | 42.4 ± 0.0 | 0 | 0 | 42.4 | 102.1 | 0.00 |
| Greedy | 1 | 30.6 | 30.6 ± 0.0 | 0 | 0 | 30.6 | 96.1 | 0.00 |
| Simulated Annealing | 5 | 26.3 | 26.3 ± 0.1 | 0 | 0 | 26.3 | 87.6 | 2.23 |
| Tabu Search | 5 | 26.4 | 26.4 ± 0.0 | 0 | 0 | 26.4 | 87.8 | 1.47 |

## easy_evening_s11

Shared benchmark, easy: 8 stations, 2 vans, straight-line distances and one depot. 26 scooters are missing in deficit zones.

| Method | Runs | Official score, best | Official score, mean ± std | Unmet (best run) | Uncollected (best run) | Distance, best run (km) | Max van time, best run (min) | Runtime, mean (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 1 | 2600.0 | 2600.0 ± 0.0 | 26 | 0 | 0.0 | 0.0 | 0.00 |
| Greedy (benchmark) | 1 | 30.0 | 30.0 ± 0.0 | 0 | 0 | 30.0 | 85.9 | 0.00 |
| Greedy | 1 | 22.4 | 22.4 ± 0.0 | 0 | 0 | 22.4 | 70.9 | 0.00 |
| Simulated Annealing | 5 | 20.1 | 20.1 ± 0.0 | 0 | 0 | 20.1 | 66.1 | 2.10 |
| Tabu Search | 5 | 20.1 | 20.2 ± 0.1 | 0 | 0 | 20.1 | 66.1 | 1.51 |

## easy_night_s11

Shared benchmark, easy: 8 stations, 2 vans, straight-line distances and one depot. 33 low-battery scooters must go to the depot. 15 scooters are missing in deficit zones.

| Method | Runs | Official score, best | Official score, mean ± std | Unmet (best run) | Uncollected (best run) | Distance, best run (km) | Max van time, best run (min) | Runtime, mean (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 1 | 3150.0 | 3150.0 ± 0.0 | 15 | 33 | 0.0 | 0.0 | 0.00 |
| Greedy (benchmark) | 1 | 45.3 | 45.3 ± 0.0 | 0 | 0 | 45.3 | 116.2 | 0.00 |
| Greedy | 1 | 19.7 | 19.7 ± 0.0 | 0 | 0 | 19.7 | 67.5 | 0.00 |
| Simulated Annealing | 5 | 17.6 | 17.8 ± 0.2 | 0 | 0 | 17.6 | 44.8 | 2.45 |
| Tabu Search | 5 | 17.8 | 18.0 ± 0.2 | 0 | 0 | 17.8 | 42.7 | 2.23 |

### Best plan (Simulated Annealing)

All imbalances are resolved.

| Van | Zones | Scooters picked up | Low-battery collected |
| --- | --- | --- | --- |
| v0 | s005 (transit), s002 (business), s001 (transit), s000 (residential), s007 (leisure) | 3 | 18 |
| v1 | s007 (leisure), s002 (business), s006 (business), s004 (residential), s005 (transit), s000 (residential), s003 (leisure) | 12 | 15 |

#### v0: starts at Depot, 8.7 km, 38.4 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | s005 (transit) | Collect 6 low-battery | Depot > s005 (transit) | 2.2 | 1.1 | 22:02 | 6 |
| 2 | Depot | Unload 6 | s005 (transit) > Depot | 2.2 | 1.1 | 22:07 | 0 |
| 3 | s002 (business) | Pick up 1, Collect 2 low-battery | Depot > s002 (business) | 3.9 | 2.0 | 22:14 | 3 |
| 4 | s001 (transit) | Pick up 2, Collect 3 low-battery | s002 (business) > s001 (transit) | 2.5 | 1.3 | 22:18 | 8 |
| 5 | s000 (residential) | Drop off 3, Collect 2 low-battery | s001 (transit) > s000 (residential) | 2.2 | 1.1 | 22:23 | 7 |
| 6 | Depot | Unload 7 | s000 (residential) > Depot | 1.6 | 0.8 | 22:27 | 0 |
| 7 | s007 (leisure) | Collect 5 low-battery | Depot > s007 (leisure) | 1.4 | 0.7 | 22:32 | 5 |
| 8 | Depot | Unload 5 | s007 (leisure) > Depot | 1.4 | 0.7 | 22:36 | 0 |

#### v1: starts at Depot, 8.9 km, 44.8 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | s007 (leisure) | Pick up 2 | Depot > s007 (leisure) | 1.4 | 0.7 | 22:01 | 2 |
| 2 | s002 (business) | Pick up 1 | s007 (leisure) > s002 (business) | 2.9 | 1.5 | 22:05 | 3 |
| 3 | s006 (business) | Pick up 1, Collect 3 low-battery | s002 (business) > s006 (business) | 1.3 | 0.6 | 22:07 | 7 |
| 4 | s004 (residential) | Drop off 4, Collect 5 low-battery | s006 (business) > s004 (residential) | 0.7 | 0.3 | 22:10 | 8 |
| 5 | Depot | Unload 8 | s004 (residential) > Depot | 4.0 | 2.0 | 22:18 | 0 |
| 6 | s005 (transit) | Pick up 7 | Depot > s005 (transit) | 2.2 | 1.1 | 22:24 | 7 |
| 7 | s000 (residential) | Drop off 7 | s005 (transit) > s000 (residential) | 1.2 | 0.6 | 22:29 | 0 |
| 8 | s003 (leisure) | Pick up 1, Collect 7 low-battery | s000 (residential) > s003 (leisure) | 1.3 | 0.7 | 22:34 | 8 |
| 9 | s000 (residential) | Drop off 1 | s003 (leisure) > s000 (residential) | 1.3 | 0.7 | 22:39 | 7 |
| 10 | Depot | Unload 7 | s000 (residential) > Depot | 1.6 | 0.8 | 22:41 | 0 |


## medium_morning_s11

Shared benchmark, medium: 24 stations, 3 vans, straight-line distances and one depot. 82 scooters are missing in deficit zones.

| Method | Runs | Official score, best | Official score, mean ± std | Unmet (best run) | Uncollected (best run) | Distance, best run (km) | Max van time, best run (min) | Runtime, mean (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 1 | 8200.0 | 8200.0 ± 0.0 | 82 | 0 | 0.0 | 0.0 | 0.00 |
| Greedy (benchmark) | 1 | 462.4 | 462.4 ± 0.0 | 3 | 0 | 162.4 | 149.5 | 0.00 |
| Greedy | 1 | 99.7 | 99.7 ± 0.0 | 0 | 0 | 99.7 | 149.3 | 0.00 |
| Simulated Annealing | 5 | 70.9 | 74.5 ± 2.6 | 0 | 0 | 70.9 | 137.8 | 4.06 |
| Tabu Search | 5 | 71.9 | 74.8 ± 2.0 | 0 | 0 | 71.9 | 134.1 | 3.26 |

## medium_daytime_s11

Shared benchmark, medium: 24 stations, 3 vans, straight-line distances and one depot. 94 scooters are missing in deficit zones.

| Method | Runs | Official score, best | Official score, mean ± std | Unmet (best run) | Uncollected (best run) | Distance, best run (km) | Max van time, best run (min) | Runtime, mean (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 1 | 9400.0 | 9400.0 ± 0.0 | 94 | 0 | 0.0 | 0.0 | 0.00 |
| Greedy (benchmark) | 1 | 465.7 | 465.7 ± 0.0 | 3 | 0 | 165.7 | 147.2 | 0.00 |
| Greedy | 1 | 95.4 | 95.4 ± 0.0 | 0 | 0 | 95.4 | 149.3 | 0.00 |
| Simulated Annealing | 5 | 67.2 | 69.5 ± 1.3 | 0 | 0 | 67.2 | 116.9 | 3.24 |
| Tabu Search | 5 | 68.4 | 70.4 ± 1.6 | 0 | 0 | 68.4 | 139.1 | 2.96 |

### Best plan (Simulated Annealing)

All imbalances are resolved.

| Van | Zones | Scooters picked up |
| --- | --- | --- |
| v0 | No work | 0 |
| v1 | s004 (residential), s019 (leisure), s006 (business), s013 (transit), s016 (residential), s018 (business), s017 (transit), s007 (leisure), s000 (residential), s011 (leisure), s021 (transit), s023 (leisure), s009 (transit), s010 (business) | 48 |
| v2 | s005 (transit), s003 (leisure), s012 (residential), s014 (business), s020 (residential), s010 (business), s015 (leisure), s001 (transit), s002 (business), s008 (residential), s022 (business) | 46 |

#### v0: starts at Depot, 0.0 km, 0.0 min

This van has no work.

#### v1: starts at Depot, 31.7 km, 111.5 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | s004 (residential) | Pick up 11 | Depot > s004 (residential) | 8.2 | 4.1 | 10:08 | 11 |
| 2 | s019 (leisure) | Drop off 2 | s004 (residential) > s019 (leisure) | 4.7 | 2.4 | 10:18 | 9 |
| 3 | s006 (business) | Drop off 8 | s019 (leisure) > s006 (business) | 5.4 | 2.7 | 10:25 | 1 |
| 4 | s013 (transit) | Drop off 1 | s006 (business) > s013 (transit) | 9.7 | 4.9 | 10:39 | 0 |
| 5 | s004 (residential) | Pick up 3 | s013 (transit) > s004 (residential) | 1.9 | 0.9 | 10:41 | 3 |
| 6 | s016 (residential) | Pick up 8 | s004 (residential) > s016 (residential) | 0.7 | 0.3 | 10:43 | 11 |
| 7 | s018 (business) | Drop off 8 | s016 (residential) > s018 (business) | 3.1 | 1.5 | 10:50 | 3 |
| 8 | s017 (transit) | Pick up 9 | s018 (business) > s017 (transit) | 2.5 | 1.2 | 10:57 | 12 |
| 9 | s007 (leisure) | Drop off 9 | s017 (transit) > s007 (leisure) | 3.2 | 1.6 | 11:04 | 3 |
| 10 | s000 (residential) | Pick up 4 | s007 (leisure) > s000 (residential) | 5.4 | 2.7 | 11:14 | 7 |
| 11 | s011 (leisure) | Drop off 2 | s000 (residential) > s011 (leisure) | 2.7 | 1.4 | 11:19 | 5 |
| 12 | s021 (transit) | Pick up 6 | s011 (leisure) > s021 (transit) | 2.0 | 1.0 | 11:22 | 11 |
| 13 | s023 (leisure) | Drop off 10 | s021 (transit) > s023 (leisure) | 1.4 | 0.7 | 11:26 | 1 |
| 14 | s009 (transit) | Pick up 7 | s023 (leisure) > s009 (transit) | 2.3 | 1.2 | 11:34 | 8 |
| 15 | s010 (business) | Drop off 8 | s009 (transit) > s010 (business) | 7.2 | 3.6 | 11:44 | 0 |
| 16 | Depot | Return | s010 (business) > Depot | 3.0 | 1.5 | 11:51 | 0 |

#### v2: starts at Depot, 35.4 km, 116.9 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | s005 (transit) | Pick up 10 | Depot > s005 (transit) | 7.0 | 3.5 | 10:07 | 10 |
| 2 | s003 (leisure) | Drop off 10 | s005 (transit) > s003 (leisure) | 1.8 | 0.9 | 10:14 | 0 |
| 3 | s012 (residential) | Pick up 11 | s003 (leisure) > s012 (residential) | 7.0 | 3.5 | 10:26 | 11 |
| 4 | s014 (business) | Drop off 11 | s012 (residential) > s014 (business) | 11.8 | 5.9 | 10:43 | 0 |
| 5 | s020 (residential) | Pick up 9 | s014 (business) > s020 (residential) | 4.6 | 2.3 | 10:53 | 9 |
| 6 | s010 (business) | Drop off 4 | s020 (residential) > s010 (business) | 4.5 | 2.3 | 11:02 | 5 |
| 7 | s015 (leisure) | Drop off 5 | s010 (business) > s015 (leisure) | 9.3 | 4.6 | 11:14 | 0 |
| 8 | s001 (transit) | Pick up 11 | s015 (leisure) > s001 (transit) | 1.5 | 0.7 | 11:18 | 11 |
| 9 | s002 (business) | Drop off 4 | s001 (transit) > s002 (business) | 4.1 | 2.0 | 11:27 | 7 |
| 10 | s008 (residential) | Pick up 5 | s002 (business) > s008 (residential) | 5.1 | 2.5 | 11:34 | 12 |
| 11 | s022 (business) | Drop off 10 | s008 (residential) > s022 (business) | 2.1 | 1.0 | 11:39 | 2 |
| 12 | s014 (business) | Drop off 2 | s022 (business) > s014 (business) | 5.9 | 3.0 | 11:50 | 0 |
| 13 | Depot | Return | s014 (business) > Depot | 6.1 | 3.1 | 11:57 | 0 |


## medium_evening_s11

Shared benchmark, medium: 24 stations, 3 vans, straight-line distances and one depot. 67 scooters are missing in deficit zones.

| Method | Runs | Official score, best | Official score, mean ± std | Unmet (best run) | Uncollected (best run) | Distance, best run (km) | Max van time, best run (min) | Runtime, mean (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 1 | 6700.0 | 6700.0 ± 0.0 | 67 | 0 | 0.0 | 0.0 | 0.00 |
| Greedy (benchmark) | 1 | 767.7 | 767.7 ± 0.0 | 6 | 0 | 167.7 | 143.3 | 0.00 |
| Greedy | 1 | 106.5 | 106.5 ± 0.0 | 0 | 0 | 106.5 | 146.1 | 0.00 |
| Simulated Annealing | 5 | 70.6 | 72.6 ± 1.7 | 0 | 0 | 70.6 | 146.3 | 4.35 |
| Tabu Search | 5 | 65.2 | 67.0 ± 1.7 | 0 | 0 | 65.2 | 112.3 | 3.59 |

## medium_night_s11

Shared benchmark, medium: 24 stations, 3 vans, straight-line distances and one depot. 102 low-battery scooters must go to the depot. 65 scooters are missing in deficit zones.

| Method | Runs | Official score, best | Official score, mean ± std | Unmet (best run) | Uncollected (best run) | Distance, best run (km) | Max van time, best run (min) | Runtime, mean (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 1 | 11600.0 | 11600.0 ± 0.0 | 65 | 102 | 0.0 | 0.0 | 0.00 |
| Greedy (benchmark) | 1 | 4667.3 | 4667.3 ± 0.0 | 32 | 26 | 167.3 | 149.8 | 0.00 |
| Greedy | 1 | 3069.1 | 3069.1 ± 0.0 | 0 | 58 | 169.1 | 149.7 | 0.02 |
| Simulated Annealing | 5 | 390.1 | 499.5 ± 106.2 | 0 | 5 | 140.1 | 148.1 | 8.24 |
| Tabu Search | 5 | 393.0 | 509.1 ± 96.7 | 0 | 5 | 143.0 | 149.6 | 7.58 |

## hard_morning_s11

Shared benchmark, hard: 64 stations, 5 vans, straight-line distances and one depot. 197 scooters are missing in deficit zones.

| Method | Runs | Official score, best | Official score, mean ± std | Unmet (best run) | Uncollected (best run) | Distance, best run (km) | Max van time, best run (min) | Runtime, mean (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 1 | 19700.0 | 19700.0 ± 0.0 | 197 | 0 | 0.0 | 0.0 | 0.00 |
| Greedy (benchmark) | 1 | 4854.7 | 4854.7 ± 0.0 | 45 | 0 | 354.7 | 176.9 | 0.01 |
| Greedy | 1 | 3252.5 | 3252.5 ± 0.0 | 29 | 0 | 352.5 | 179.6 | 0.02 |
| Simulated Annealing | 5 | 271.4 | 282.0 ± 10.7 | 0 | 0 | 271.4 | 164.9 | 6.70 |
| Tabu Search | 5 | 264.2 | 289.8 ± 19.3 | 0 | 0 | 264.2 | 175.9 | 5.17 |

## hard_daytime_s11

Shared benchmark, hard: 64 stations, 5 vans, straight-line distances and one depot. 353 scooters are missing in deficit zones.

| Method | Runs | Official score, best | Official score, mean ± std | Unmet (best run) | Uncollected (best run) | Distance, best run (km) | Max van time, best run (min) | Runtime, mean (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 1 | 35300.0 | 35300.0 ± 0.0 | 353 | 0 | 0.0 | 0.0 | 0.00 |
| Greedy (benchmark) | 1 | 17846.4 | 17846.4 ± 0.0 | 175 | 0 | 346.4 | 177.7 | 0.01 |
| Greedy | 1 | 13106.5 | 13106.5 ± 0.0 | 128 | 0 | 306.5 | 177.2 | 0.01 |
| Simulated Annealing | 5 | 13008.6 | 13016.3 ± 5.7 | 128 | 0 | 208.6 | 179.4 | 6.40 |
| Tabu Search | 5 | 12987.2 | 13001.8 ± 8.5 | 128 | 0 | 187.2 | 179.3 | 4.61 |

## hard_evening_s11

Shared benchmark, hard: 64 stations, 5 vans, straight-line distances and one depot. 180 scooters are missing in deficit zones.

| Method | Runs | Official score, best | Official score, mean ± std | Unmet (best run) | Uncollected (best run) | Distance, best run (km) | Max van time, best run (min) | Runtime, mean (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 1 | 18000.0 | 18000.0 ± 0.0 | 180 | 0 | 0.0 | 0.0 | 0.00 |
| Greedy (benchmark) | 1 | 5158.8 | 5158.8 ± 0.0 | 48 | 0 | 358.8 | 179.3 | 0.01 |
| Greedy | 1 | 2160.6 | 2160.6 ± 0.0 | 18 | 0 | 360.6 | 180.0 | 0.01 |
| Simulated Annealing | 5 | 245.0 | 249.0 ± 3.3 | 0 | 0 | 245.0 | 179.0 | 5.83 |
| Tabu Search | 5 | 248.5 | 252.8 ± 4.1 | 0 | 0 | 248.5 | 168.1 | 4.56 |

### Best plan (Simulated Annealing)

All imbalances are resolved.

| Van | Zones | Scooters picked up |
| --- | --- | --- |
| v0 | No work | 0 |
| v1 | s008 (residential), s007 (leisure), s052 (residential), s019 (leisure), s044 (residential), s012 (residential), s062 (business), s053 (transit), s002 (business), s061 (transit), s024 (residential), s057 (transit), s013 (transit), s028 (residential), s017 (transit), s039 (leisure), s033 (transit), s016 (residential), s005 (transit), s031 (leisure) | 55 |
| v2 | s020 (residential), s059 (leisure), s006 (business), s018 (business), s038 (business), s001 (transit), s055 (leisure), s042 (business), s058 (business), s035 (leisure), s023 (leisure), s056 (residential), s021 (transit), s047 (leisure), s034 (business), s063 (leisure), s054 (business), s028 (residential), s017 (transit), s009 (transit) | 54 |
| v3 | s028 (residential), s032 (residential), s023 (leisure), s000 (residential), s004 (residential), s063 (leisure), s013 (transit), s036 (residential), s062 (business), s044 (residential), s012 (residential), s050 (business), s052 (residential), s022 (business), s045 (transit), s037 (transit), s010 (business) | 36 |
| v4 | s027 (leisure), s043 (leisure), s007 (leisure), s003 (leisure), s060 (residential), s051 (leisure), s046 (business), s040 (residential), s041 (transit), s026 (business), s048 (residential), s049 (transit), s029 (transit), s015 (leisure) | 35 |

#### v0: starts at Depot, 0.0 km, 0.0 min

This van has no work.

#### v1: starts at Depot, 61.4 km, 177.8 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | s008 (residential) | Pick up 8 | Depot > s008 (residential) | 6.3 | 3.2 | 17:06 | 8 |
| 2 | s007 (leisure) | Drop off 5 | s008 (residential) > s007 (leisure) | 3.7 | 1.9 | 17:14 | 3 |
| 3 | s052 (residential) | Pick up 9 | s007 (leisure) > s052 (residential) | 13.3 | 6.6 | 17:30 | 12 |
| 4 | s019 (leisure) | Drop off 7 | s052 (residential) > s019 (leisure) | 4.8 | 2.4 | 17:39 | 5 |
| 5 | s044 (residential) | Pick up 7 | s019 (leisure) > s044 (residential) | 6.6 | 3.3 | 17:49 | 12 |
| 6 | s012 (residential) | Pick up 4 | s044 (residential) > s012 (residential) | 7.7 | 3.8 | 18:00 | 16 |
| 7 | s062 (business) | Drop off 2 | s012 (residential) > s062 (business) | 10.5 | 5.2 | 18:13 | 14 |
| 8 | s053 (transit) | Drop off 7 | s062 (business) > s053 (transit) | 7.6 | 3.8 | 18:22 | 7 |
| 9 | s002 (business) | Pick up 3 | s053 (transit) > s002 (business) | 4.2 | 2.1 | 18:29 | 10 |
| 10 | s061 (transit) | Drop off 2 | s002 (business) > s061 (transit) | 3.3 | 1.7 | 18:34 | 8 |
| 11 | s024 (residential) | Pick up 6 | s061 (transit) > s024 (residential) | 5.0 | 2.5 | 18:40 | 14 |
| 12 | s057 (transit) | Drop off 5 | s024 (residential) > s057 (transit) | 1.2 | 0.6 | 18:44 | 9 |
| 13 | s013 (transit) | Drop off 3 | s057 (transit) > s013 (transit) | 1.6 | 0.8 | 18:48 | 6 |
| 14 | s028 (residential) | Pick up 5 | s013 (transit) > s028 (residential) | 11.1 | 5.5 | 19:01 | 11 |
| 15 | s017 (transit) | Drop off 2 | s028 (residential) > s017 (transit) | 5.7 | 2.9 | 19:09 | 9 |
| 16 | s039 (leisure) | Drop off 4 | s017 (transit) > s039 (leisure) | 4.9 | 2.5 | 19:15 | 5 |
| 17 | s033 (transit) | Drop off 5 | s039 (leisure) > s033 (transit) | 4.1 | 2.1 | 19:21 | 0 |
| 18 | s016 (residential) | Pick up 13 | s033 (transit) > s016 (residential) | 6.8 | 3.4 | 19:30 | 13 |
| 19 | s005 (transit) | Drop off 7 | s016 (residential) > s005 (transit) | 0.6 | 0.3 | 19:38 | 6 |
| 20 | s031 (leisure) | Drop off 3 | s005 (transit) > s031 (leisure) | 1.1 | 0.6 | 19:42 | 3 |
| 21 | s039 (leisure) | Drop off 3 | s031 (leisure) > s039 (leisure) | 9.1 | 4.6 | 19:53 | 0 |
| 22 | Depot | Return | s039 (leisure) > Depot | 3.5 | 1.8 | 19:58 | 0 |

#### v2: starts at Depot, 62.5 km, 179.0 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | s020 (residential) | Pick up 11 | Depot > s020 (residential) | 12.0 | 6.0 | 17:12 | 11 |
| 2 | s059 (leisure) | Drop off 6 | s020 (residential) > s059 (leisure) | 2.4 | 1.2 | 17:20 | 5 |
| 3 | s006 (business) | Pick up 3 | s059 (leisure) > s006 (business) | 6.9 | 3.4 | 17:30 | 8 |
| 4 | s018 (business) | Drop off 3 | s006 (business) > s018 (business) | 2.7 | 1.4 | 17:34 | 5 |
| 5 | s038 (business) | Pick up 8 | s018 (business) > s038 (business) | 1.4 | 0.7 | 17:37 | 13 |
| 6 | s001 (transit) | Drop off 2 | s038 (business) > s001 (transit) | 2.6 | 1.3 | 17:43 | 11 |
| 7 | s055 (leisure) | Drop off 4 | s001 (transit) > s055 (leisure) | 0.5 | 0.2 | 17:45 | 7 |
| 8 | s042 (business) | Drop off 2 | s055 (leisure) > s042 (business) | 0.4 | 0.2 | 17:47 | 5 |
| 9 | s058 (business) | Pick up 1 | s042 (business) > s058 (business) | 12.5 | 6.3 | 18:01 | 6 |
| 10 | s035 (leisure) | Drop off 2 | s058 (business) > s035 (leisure) | 11.8 | 5.9 | 18:13 | 4 |
| 11 | s023 (leisure) | Drop off 2 | s035 (leisure) > s023 (leisure) | 14.1 | 7.0 | 18:28 | 2 |
| 12 | s056 (residential) | Pick up 8 | s023 (leisure) > s056 (residential) | 5.7 | 2.8 | 18:35 | 10 |
| 13 | s021 (transit) | Drop off 5 | s056 (residential) > s021 (transit) | 3.5 | 1.7 | 18:42 | 5 |
| 14 | s056 (residential) | Pick up 11 | s021 (transit) > s056 (residential) | 3.5 | 1.7 | 18:48 | 16 |
| 15 | s047 (leisure) | Drop off 4 | s056 (residential) > s047 (leisure) | 8.9 | 4.5 | 19:03 | 12 |
| 16 | s034 (business) | Drop off 1 | s047 (leisure) > s034 (business) | 6.2 | 3.1 | 19:11 | 11 |
| 17 | s063 (leisure) | Drop off 10 | s034 (business) > s063 (leisure) | 3.9 | 1.9 | 19:15 | 1 |
| 18 | s054 (business) | Pick up 2 | s063 (leisure) > s054 (business) | 9.6 | 4.8 | 19:30 | 3 |
| 19 | s028 (residential) | Pick up 10 | s054 (business) > s028 (residential) | 2.4 | 1.2 | 19:33 | 13 |
| 20 | s017 (transit) | Drop off 9 | s028 (residential) > s017 (transit) | 5.7 | 2.9 | 19:44 | 4 |
| 21 | s009 (transit) | Drop off 4 | s017 (transit) > s009 (transit) | 2.3 | 1.2 | 19:51 | 0 |
| 22 | Depot | Return | s009 (transit) > Depot | 6.1 | 3.0 | 19:59 | 0 |

#### v3: starts at Depot, 67.5 km, 171.1 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | s028 (residential) | Pick up 1 | Depot > s028 (residential) | 12.6 | 6.3 | 17:13 | 1 |
| 2 | s032 (residential) | Pick up 3 | s028 (residential) > s032 (residential) | 1.1 | 0.6 | 17:14 | 4 |
| 3 | s023 (leisure) | Drop off 3 | s032 (residential) > s023 (leisure) | 3.7 | 1.9 | 17:19 | 1 |
| 4 | s000 (residential) | Pick up 1 | s023 (leisure) > s000 (residential) | 4.6 | 2.3 | 17:26 | 2 |
| 5 | s004 (residential) | Pick up 8 | s000 (residential) > s004 (residential) | 2.1 | 1.0 | 17:28 | 10 |
| 6 | s063 (leisure) | Drop off 6 | s004 (residential) > s063 (leisure) | 9.8 | 4.9 | 17:42 | 4 |
| 7 | s013 (transit) | Drop off 3 | s063 (leisure) > s013 (transit) | 5.4 | 2.7 | 17:50 | 1 |
| 8 | s036 (residential) | Pick up 6 | s013 (transit) > s036 (residential) | 10.2 | 5.1 | 18:02 | 7 |
| 9 | s062 (business) | Drop off 6 | s036 (residential) > s062 (business) | 3.7 | 1.9 | 18:09 | 1 |
| 10 | s044 (residential) | Pick up 6 | s062 (business) > s044 (residential) | 14.5 | 7.3 | 18:26 | 7 |
| 11 | s012 (residential) | Pick up 3 | s044 (residential) > s012 (residential) | 7.7 | 3.8 | 18:37 | 10 |
| 12 | s050 (business) | Drop off 3 | s012 (residential) > s050 (business) | 4.2 | 2.1 | 18:43 | 7 |
| 13 | s052 (residential) | Pick up 3 | s050 (business) > s052 (residential) | 6.1 | 3.1 | 18:50 | 10 |
| 14 | s022 (business) | Pick up 5 | s052 (residential) > s022 (business) | 13.5 | 6.8 | 19:05 | 15 |
| 15 | s045 (transit) | Drop off 7 | s022 (business) > s045 (transit) | 9.6 | 4.8 | 19:17 | 8 |
| 16 | s037 (transit) | Drop off 6 | s045 (transit) > s037 (transit) | 6.0 | 3.0 | 19:27 | 2 |
| 17 | s010 (business) | Drop off 2 | s037 (transit) > s010 (business) | 9.9 | 4.9 | 19:40 | 0 |
| 18 | Depot | Return | s010 (business) > Depot | 10.3 | 5.2 | 19:51 | 0 |

#### v4: starts at Depot, 53.5 km, 142.1 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | s027 (leisure) | Pick up 1 | Depot > s027 (leisure) | 5.2 | 2.6 | 17:05 | 1 |
| 2 | s043 (leisure) | Pick up 4 | s027 (leisure) > s043 (leisure) | 4.8 | 2.4 | 17:11 | 5 |
| 3 | s007 (leisure) | Drop off 3 | s043 (leisure) > s007 (leisure) | 3.7 | 1.8 | 17:16 | 2 |
| 4 | s003 (leisure) | Drop off 1 | s007 (leisure) > s003 (leisure) | 6.2 | 3.1 | 17:24 | 1 |
| 5 | s060 (residential) | Pick up 12 | s003 (leisure) > s060 (residential) | 6.1 | 3.1 | 17:31 | 13 |
| 6 | s051 (leisure) | Drop off 11 | s060 (residential) > s051 (leisure) | 12.8 | 6.4 | 17:49 | 2 |
| 7 | s046 (business) | Pick up 1 | s051 (leisure) > s046 (business) | 16.8 | 8.4 | 18:12 | 3 |
| 8 | s040 (residential) | Pick up 5 | s046 (business) > s040 (residential) | 1.6 | 0.8 | 18:14 | 8 |
| 9 | s041 (transit) | Drop off 6 | s040 (residential) > s041 (transit) | 2.9 | 1.4 | 18:19 | 2 |
| 10 | s026 (business) | Pick up 3 | s041 (transit) > s026 (business) | 8.3 | 4.2 | 18:31 | 5 |
| 11 | s048 (residential) | Pick up 9 | s026 (business) > s048 (residential) | 1.6 | 0.8 | 18:34 | 14 |
| 12 | s049 (transit) | Drop off 8 | s048 (residential) > s049 (transit) | 13.5 | 6.8 | 18:52 | 6 |
| 13 | s029 (transit) | Drop off 5 | s049 (transit) > s029 (transit) | 11.8 | 5.9 | 19:07 | 1 |
| 14 | s015 (leisure) | Drop off 1 | s029 (transit) > s015 (leisure) | 3.8 | 1.9 | 19:14 | 0 |
| 15 | Depot | Return | s015 (leisure) > Depot | 7.8 | 3.9 | 19:22 | 0 |


## hard_night_s11

Shared benchmark, hard: 64 stations, 5 vans, straight-line distances and one depot. 319 low-battery scooters must go to the depot. 177 scooters are missing in deficit zones.

| Method | Runs | Official score, best | Official score, mean ± std | Unmet (best run) | Uncollected (best run) | Distance, best run (km) | Max van time, best run (min) | Runtime, mean (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Do nothing (benchmark) | 1 | 33650.0 | 33650.0 ± 0.0 | 177 | 319 | 0.0 | 0.0 | 0.00 |
| Greedy (benchmark) | 1 | 22188.2 | 22188.2 ± 0.0 | 128 | 181 | 338.2 | 179.8 | 0.02 |
| Greedy | 1 | 18115.7 | 18115.7 ± 0.0 | 25 | 305 | 365.7 | 179.9 | 0.05 |
| Simulated Annealing | 5 | 12408.5 | 12954.4 ± 295.1 | 24 | 194 | 308.5 | 179.9 | 10.25 |
| Tabu Search | 5 | 12255.6 | 12658.1 ± 296.7 | 21 | 197 | 305.6 | 179.2 | 10.17 |
