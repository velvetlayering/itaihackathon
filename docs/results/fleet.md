# Fleet size comparison

Algorithm: Simulated Annealing, best of 3 runs per size and the best plan of the smaller fleet (extra vans may stay idle), no road events. For shared cases, changing the fleet is our extension, so these scores are not comparable with other teams. Created with `python -m rebalancer fleet`.

### easy_evening_s11

| Vans available | Vans used | Missing scooters | Uncollected | Distance (km) | Max van time (min) | Score |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 1 | 0 | 0 | 20.1 | 66.1 | 20.1 |
| 3 | 1 | 0 | 0 | 20.1 | 66.1 | 20.1 |
| 4 | 1 | 0 | 0 | 20.1 | 66.1 | 20.1 |
| 5 | 1 | 0 | 0 | 20.1 | 66.1 | 20.1 |

### medium_evening_s11

| Vans available | Vans used | Missing scooters | Uncollected | Distance (km) | Max van time (min) | Score |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 2 | 0 | 0 | 66.3 | 100.6 | 66.3 |
| 3 | 2 | 0 | 0 | 66.3 | 100.6 | 66.3 |
| 4 | 2 | 0 | 0 | 66.3 | 100.6 | 66.3 |
| 5 | 2 | 0 | 0 | 66.3 | 100.6 | 66.3 |

### hard_evening_s11

| Vans available | Vans used | Missing scooters | Uncollected | Distance (km) | Max van time (min) | Score |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 2 | 66 | 0 | 122.5 | 179.8 | 6722.5 |
| 3 | 3 | 31 | 0 | 192.6 | 179.3 | 3292.6 |
| 4 | 4 | 1 | 0 | 254.9 | 178.2 | 354.9 |
| 5 | 5 | 0 | 0 | 248.9 | 154.7 | 248.9 |

### Miami: quiet night

| Vans available | Vans used | Missing scooters | Distance (km) | Max van time (min) |
| --- | --- | --- | --- | --- |
| 2 | 2 | 0 | 77.7 | 113.8 |
| 3 | 3 | 0 | 70.5 | 64.3 |
| 4 | 3 | 0 | 70.5 | 64.3 |
| 5 | 3 | 0 | 70.5 | 64.3 |

### Miami: before the evening

| Vans available | Vans used | Missing scooters | Distance (km) | Max van time (min) |
| --- | --- | --- | --- | --- |
| 2 | 2 | 2 | 108.2 | 119.9 |
| 3 | 3 | 0 | 101.3 | 101.9 |
| 4 | 4 | 0 | 94.0 | 76.5 |
| 5 | 4 | 0 | 94.0 | 76.5 |

### Miami: evening rush after a match

| Vans available | Vans used | Missing scooters | Distance (km) | Max van time (min) |
| --- | --- | --- | --- | --- |
| 2 | 2 | 22 | 64.1 | 116.1 |
| 3 | 3 | 6 | 106.7 | 116.9 |
| 4 | 4 | 0 | 136.4 | 119.4 |
| 5 | 4 | 0 | 136.4 | 119.4 |
