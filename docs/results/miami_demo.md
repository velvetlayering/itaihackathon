# Miami demo results

These scenarios are ours and are not part of the shared benchmark. They show road traffic, scripted closures and replanning. Created with `python -m rebalancer demo`.

## Miami: quiet night

10 zones, 150 scooters, 2 vans, free roads and a long time window. 44 scooters are missing in deficit zones. Work starts at 01:00 and must end by 07:00.

| Method | Runs | Distance, mean ± std (km) | Missing (best run) | Distance, best run (km) | Max van time, best run (min) | Runtime, mean (s) |
| --- | --- | --- | --- | --- | --- | --- |
| Greedy | 1 | 109.4 ± 0.0 | 0 | 109.4 | 120.5 | 0.00 |
| Simulated Annealing | 5 | 78.4 ± 0.6 | 0 | 77.7 | 113.8 | 2.45 |
| Tabu Search | 5 | 79.1 ± 0.3 | 0 | 78.9 | 116.9 | 1.84 |

### Best plan with scripted road events

- 01:10 (minute 10): Collins Avenue North, close (accident)

| Method | Missing | Distance (km) | Max van time (min) | On time | Full replans | Accepted | Slowest replan (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Greedy | 0 | 126.0 | 118.9 | yes | 1 | 1 | 0.00 |
| Simulated Annealing | 0 | 91.7 | 118.2 | yes | 1 | 0 | 0.50 |
| Tabu Search | 0 | 93.0 | 121.3 | yes | 1 | 0 | 0.39 |

### Best plan (Simulated Annealing)

All imbalances are resolved.

| Van | Zones | Scooters picked up |
| --- | --- | --- |
| V1 | Government Center Station, Brickell City Centre, The Roads, Brickell Financial District, Douglas Road Station, Miracle Mile, Grapeland Heights, Health District, Convention Center, North Bay Village | 34 |
| V2 | Convention Center, North Bay Village | 10 |

#### V1: starts at Government Center Station, 65.5 km, 113.8 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Government Center Station | Pick up 3 | Government Center Station | 0.0 | 0.0 | 01:00 | 3 |
| 2 | Brickell City Centre | Pick up 7 | Government Center Station > Brickell Station > Brickell City Centre | 3.7 | 2.3 | 01:06 | 10 |
| 3 | The Roads | Drop off 10 | Brickell City Centre > Brickell Station > The Roads | 3.9 | 2.4 | 01:12 | 0 |
| 4 | Brickell City Centre | Pick up 2 | The Roads > Brickell Station > Brickell City Centre | 3.9 | 2.4 | 01:17 | 2 |
| 5 | Brickell Financial District | Pick up 8 | Brickell City Centre > Brickell Financial District | 1.5 | 1.1 | 01:21 | 10 |
| 6 | The Roads | Drop off 6 | Brickell Financial District > Brickell Station > The Roads | 4.5 | 2.7 | 01:27 | 4 |
| 7 | Douglas Road Station | Pick up 3 | The Roads > I-95 / US-1 > Vizcaya Station > Coconut Grove Station > Douglas Road Station | 9.9 | 6.7 | 01:39 | 7 |
| 8 | Miracle Mile | Pick up 3 | Douglas Road Station > Miracle Mile | 3.2 | 2.3 | 01:45 | 10 |
| 9 | Grapeland Heights | Drop off 7 | Miracle Mile > Little Havana West > SR 836 / 27th Avenue > Grapeland Heights | 10.6 | 6.7 | 01:57 | 3 |
| 10 | Health District | Pick up 5 | Grapeland Heights > SR 836 / 27th Avenue > I-95 / I-395 > Health District | 7.1 | 6.0 | 02:06 | 8 |
| 11 | Grapeland Heights | Drop off 4 | Health District > I-95 / I-395 > SR 836 / 27th Avenue > Grapeland Heights | 7.1 | 6.0 | 02:15 | 4 |
| 12 | Convention Center | Pick up 3 | Grapeland Heights > SR 836 / 27th Avenue > I-95 / I-395 > Maurice A. Ferre Park > Edgewater > Venetian Islands > Lincoln Road > Convention Center | 17.7 | 15.7 | 02:35 | 7 |
| 13 | North Bay Village | Drop off 7 | Convention Center > Mid-Beach > North Beach > North Bay Village | 14.8 | 11.4 | 02:52 | 0 |

#### V2: starts at Lincoln Road, 12.2 km, 20.4 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Convention Center | Pick up 10 | Lincoln Road > Convention Center | 1.6 | 0.8 | 01:02 | 10 |
| 2 | North Bay Village | Drop off 10 | Convention Center > Mid-Beach > North Beach > North Bay Village | 14.8 | 11.4 | 01:18 | 0 |


## Miami: before the evening

22 zones, 175 scooters, 3 vans, daytime traffic and a 2-hour window. 73 scooters are missing in deficit zones. Work starts at 15:00 and must end by 17:00.

| Method | Runs | Distance, mean ± std (km) | Missing (best run) | Distance, best run (km) | Max van time, best run (min) | Runtime, mean (s) |
| --- | --- | --- | --- | --- | --- | --- |
| Greedy | 1 | 144.2 ± 0.0 | 0 | 144.2 | 119.5 | 0.00 |
| Simulated Annealing | 5 | 101.4 ± 1.1 | 0 | 100.4 | 106.1 | 2.24 |
| Tabu Search | 5 | 101.3 ± 4.2 | 0 | 95.2 | 109.5 | 2.01 |

### Best plan with scripted road events

- 15:17 (minute 17): MacArthur Causeway East, close (accident)
- 15:45 (minute 45): US-1 Vizcaya, close (road repairs)

| Method | Missing | Distance (km) | Max van time (min) | On time | Full replans | Accepted | Slowest replan (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Greedy | 0 | 167.3 | 119.7 | yes | 2 | 1 | 0.01 |
| Simulated Annealing | 0 | 132.1 | 110.7 | yes | 2 | 1 | 0.48 |
| Tabu Search | 0 | 141.2 | 117.5 | yes | 2 | 2 | 0.41 |

### Best plan (Tabu Search)

All imbalances are resolved.

| Van | Zones | Scooters picked up |
| --- | --- | --- |
| V1 | Bayfront Park, Miami Dade College, Brickell Financial District, Calle Ocho, Shenandoah, Vizcaya Station, The Roads | 26 |
| V2 | Maurice A. Ferre Park, Fifth and Alton, Mid-Beach, North Bay Village, MiMo District, Design District, Midtown Miami, Allapattah Station, Health District, Miami Airport Station | 23 |
| V3 | Miracle Mile, Douglas Road Station, University of Miami, Coral Gables Homes, Calle Ocho, Ballpark District, Miami Airport Station | 24 |

#### V1: starts at Government Center Station, 17.0 km, 54.1 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Bayfront Park | Pick up 4 | Government Center Station > Miami Dade College > Bayfront Park | 4.1 | 1.7 | 15:04 | 4 |
| 2 | Miami Dade College | Drop off 4 | Bayfront Park > Miami Dade College | 2.1 | 0.8 | 15:08 | 0 |
| 3 | Bayfront Park | Pick up 10 | Miami Dade College > Bayfront Park | 2.1 | 0.8 | 15:12 | 10 |
| 4 | Brickell Financial District | Drop off 10 | Bayfront Park > Brickell City Centre > Brickell Financial District | 4.4 | 2.3 | 15:19 | 0 |
| 5 | Calle Ocho | Pick up 10 | Brickell Financial District > Brickell Station > Calle Ocho | 7.4 | 3.7 | 15:28 | 10 |
| 6 | Shenandoah | Drop off 1 | Calle Ocho > Shenandoah | 4.3 | 1.7 | 15:34 | 9 |
| 7 | Vizcaya Station | Drop off 9 | Shenandoah > The Roads > I-95 / US-1 > Vizcaya Station | 7.2 | 3.7 | 15:44 | 0 |
| 8 | The Roads | Pick up 2 | Vizcaya Station > I-95 / US-1 > The Roads | 2.3 | 1.1 | 15:48 | 2 |
| 9 | Vizcaya Station | Drop off 2 | The Roads > I-95 / US-1 > Vizcaya Station | 2.3 | 1.1 | 15:52 | 0 |

#### V2: starts at Lincoln Road, 51.8 km, 109.5 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Maurice A. Ferre Park | Pick up 7 | Lincoln Road > Venetian Islands > Edgewater > Maurice A. Ferre Park | 11.4 | 7.9 | 15:11 | 7 |
| 2 | Fifth and Alton | Drop off 5 | Maurice A. Ferre Park > Watson Island > Fifth and Alton | 6.7 | 5.2 | 15:20 | 2 |
| 3 | Mid-Beach | Pick up 2 | Fifth and Alton > Flamingo Park > Lincoln Road > Convention Center > Mid-Beach | 11.6 | 5.7 | 15:34 | 4 |
| 4 | North Bay Village | Drop off 3 | Mid-Beach > North Beach > North Bay Village | 14.4 | 8.8 | 15:50 | 1 |
| 5 | MiMo District | Drop off 1 | North Bay Village > Biscayne / 79th Street > MiMo District | 7.1 | 4.8 | 15:59 | 0 |
| 6 | Design District | Pick up 2 | MiMo District > Little Haiti > Design District | 7.1 | 3.3 | 16:08 | 2 |
| 7 | Midtown Miami | Pick up 3 | Design District > Midtown Miami | 2.1 | 0.9 | 16:12 | 5 |
| 8 | Allapattah Station | Drop off 5 | Midtown Miami > Biscayne / 36th Street > I-95 / I-195 > Allapattah Station | 7.4 | 4.7 | 16:22 | 0 |
| 9 | Health District | Pick up 9 | Allapattah Station > Health District | 5.6 | 3.0 | 16:29 | 9 |
| 10 | Allapattah Station | Drop off 1 | Health District > Allapattah Station | 5.6 | 3.0 | 16:37 | 8 |
| 11 | Miami Airport Station | Drop off 8 | Allapattah Station > Miami Airport Station | 8.5 | 4.6 | 16:48 | 0 |

#### V3: starts at Miracle Mile, 26.5 km, 69.5 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Miracle Mile | Pick up 10 | Miracle Mile | 0.0 | 0.0 | 15:00 | 10 |
| 2 | Douglas Road Station | Drop off 5 | Miracle Mile > Douglas Road Station | 4.2 | 2.3 | 15:06 | 5 |
| 3 | University of Miami | Drop off 5 | Douglas Road Station > University of Miami | 6.1 | 3.3 | 15:14 | 0 |
| 4 | Coral Gables Homes | Pick up 8 | University of Miami > Coral Gables Homes | 7.5 | 3.1 | 15:24 | 8 |
| 5 | Douglas Road Station | Drop off 7 | Coral Gables Homes > Douglas Road Station | 5.1 | 2.1 | 15:31 | 1 |
| 6 | Calle Ocho | Pick up 5 | Douglas Road Station > Coconut Grove Station > Shenandoah > Calle Ocho | 15.1 | 6.7 | 15:48 | 6 |
| 7 | Ballpark District | Pick up 1 | Calle Ocho > Ballpark District | 4.4 | 1.8 | 15:54 | 7 |
| 8 | Miami Airport Station | Drop off 7 | Ballpark District > SR 836 / 27th Avenue > Blue Lagoon Offices > Miami Airport Station | 11.1 | 7.4 | 16:08 | 0 |


## Miami: evening rush after a match

All 43 zones, 200 scooters, 5 vans, rush-hour traffic, a 2-hour window and a crowd at the ballpark that needs split visits. 68 scooters are missing in deficit zones. Work starts at 20:00 and must end by 22:00.

| Method | Runs | Distance, mean ± std (km) | Missing (best run) | Distance, best run (km) | Max van time, best run (min) | Runtime, mean (s) |
| --- | --- | --- | --- | --- | --- | --- |
| Greedy | 1 | 182.3 ± 0.0 | 2 | 182.3 | 119.1 | 0.00 |
| Simulated Annealing | 5 | 139.2 ± 1.8 | 0 | 136.8 | 111.2 | 2.97 |
| Tabu Search | 5 | 139.9 ± 2.8 | 0 | 136.5 | 119.8 | 2.63 |

### Best plan with scripted road events

- 20:12 (minute 12): NW 7th Street West, close (accident)
- 20:30 (minute 30): Venetian Causeway West, close (road repairs)
- 21:00 (minute 60): NW 7th Street West, open (accident cleared)

| Method | Missing | Distance (km) | Max van time (min) | On time | Full replans | Accepted | Slowest replan (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Greedy | 7 | 180.8 | 119.8 | yes | 3 | 2 | 0.02 |
| Simulated Annealing | 0 | 156.5 | 119.9 | yes | 3 | 2 | 0.71 |
| Tabu Search | 0 | 150.4 | 114.4 | yes | 3 | 2 | 0.71 |

### Best plan (Tabu Search)

All imbalances are resolved.

| Van | Zones | Scooters picked up |
| --- | --- | --- |
| V1 | Bayfront Park, Brickell City Centre, Brickell Financial District, The Roads, Virginia Key Beach | 7 |
| V2 | Maurice A. Ferre Park, Miami Dade College, Government Center Station, Brickell Station, Shenandoah, Calle Ocho, Ballpark District, Health District, Midtown Miami, Design District, Little Haiti, MiMo District, North Bay Village, North Beach | 16 |
| V3 | Shenandoah, Brickell Station, The Roads, Vizcaya Station, Dinner Key Waterfront, Coconut Grove Village, Douglas Road Station, Coral Gables Homes, University of Miami | 12 |
| V4 | Edgewater, Maurice A. Ferre Park, MiMo District, Wynwood, Overtown, Grapeland Heights, Miami Airport Station, Blue Lagoon Offices | 16 |
| V5 | Grapeland Heights, Little Havana West, Ballpark District, Allapattah Station, Wynwood, Midtown Miami, Venetian Islands, Lincoln Road, Ocean Drive, South Pointe Park, Fifth and Alton, Flamingo Park, Convention Center, Mid-Beach | 17 |

#### V1: starts at Government Center Station, 13.1 km, 41.4 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Bayfront Park | Pick up 6 | Government Center Station > Miami Dade College > Bayfront Park | 4.7 | 1.7 | 20:05 | 6 |
| 2 | Brickell City Centre | Drop off 2 | Bayfront Park > Brickell City Centre | 3.1 | 1.3 | 20:10 | 4 |
| 3 | Brickell Financial District | Drop off 3 | Brickell City Centre > Brickell Financial District | 2.6 | 1.1 | 20:14 | 1 |
| 4 | The Roads | Pick up 1 | Brickell Financial District > Brickell Station > The Roads | 6.8 | 2.7 | 20:23 | 2 |
| 5 | Virginia Key Beach | Drop off 2 | The Roads > I-95 / US-1 > Rickenbacker Toll Plaza > Virginia Key Beach | 14.2 | 6.5 | 20:39 | 0 |

#### V2: starts at Lincoln Road, 36.2 km, 114.4 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Maurice A. Ferre Park | Pick up 1 | Lincoln Road > Flamingo Park > Fifth and Alton > Watson Island > Maurice A. Ferre Park | 16.3 | 7.5 | 20:16 | 1 |
| 2 | Miami Dade College | Pick up 5 | Maurice A. Ferre Park > Miami Dade College | 2.5 | 0.9 | 20:21 | 6 |
| 3 | Government Center Station | Drop off 3 | Miami Dade College > Government Center Station | 2.3 | 0.8 | 20:25 | 3 |
| 4 | Brickell Station | Drop off 1 | Government Center Station > Brickell Station | 3.9 | 1.6 | 20:31 | 2 |
| 5 | Shenandoah | Pick up 2 | Brickell Station > The Roads > Shenandoah | 10.5 | 4.3 | 20:44 | 4 |
| 6 | Calle Ocho | Pick up 1 | Shenandoah > Calle Ocho | 4.8 | 1.7 | 20:50 | 5 |
| 7 | Ballpark District | Pick up 5 | Calle Ocho > Ballpark District | 5.0 | 1.8 | 20:57 | 10 |
| 8 | Health District | Drop off 1 | Ballpark District > Health District | 4.3 | 1.8 | 21:04 | 9 |
| 9 | Midtown Miami | Pick up 1 | Health District > Wynwood > Midtown Miami | 8.6 | 3.4 | 21:14 | 10 |
| 10 | Design District | Drop off 1 | Midtown Miami > Design District | 2.4 | 0.9 | 21:19 | 9 |
| 11 | Little Haiti | Pick up 1 | Design District > Little Haiti | 4.3 | 1.8 | 21:25 | 10 |
| 12 | MiMo District | Drop off 2 | Little Haiti > MiMo District | 4.2 | 1.5 | 21:31 | 8 |
| 13 | North Bay Village | Drop off 2 | MiMo District > Biscayne / 79th Street > North Bay Village | 10.3 | 4.8 | 21:43 | 6 |
| 14 | North Beach | Drop off 6 | North Bay Village > North Beach | 7.0 | 3.5 | 21:52 | 0 |

#### V3: starts at Miracle Mile, 22.8 km, 76.4 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Shenandoah | Pick up 3 | Miracle Mile > Shenandoah | 9.4 | 3.9 | 20:09 | 3 |
| 2 | Brickell Station | Drop off 2 | Shenandoah > The Roads > Brickell Station | 10.5 | 4.3 | 20:22 | 1 |
| 3 | The Roads | Pick up 3 | Brickell Station > The Roads | 4.1 | 1.7 | 20:28 | 4 |
| 4 | Vizcaya Station | Drop off 3 | The Roads > I-95 / US-1 > Vizcaya Station | 2.8 | 1.1 | 20:33 | 1 |
| 5 | Dinner Key Waterfront | Pick up 5 | Vizcaya Station > Dinner Key Waterfront | 9.1 | 3.7 | 20:44 | 6 |
| 6 | Coconut Grove Village | Drop off 1 | Dinner Key Waterfront > Coconut Grove Village | 3.0 | 1.1 | 20:49 | 5 |
| 7 | Douglas Road Station | Drop off 3 | Coconut Grove Village > Douglas Road Station | 5.1 | 1.8 | 20:56 | 2 |
| 8 | Coral Gables Homes | Pick up 1 | Douglas Road Station > Coral Gables Homes | 5.8 | 2.1 | 21:04 | 3 |
| 9 | University of Miami | Drop off 3 | Coral Gables Homes > University of Miami | 8.5 | 3.1 | 21:14 | 0 |

#### V4: starts at Design District, 27.0 km, 80.5 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Edgewater | Pick up 3 | Design District > Biscayne / 36th Street > Edgewater | 5.1 | 2.0 | 20:05 | 3 |
| 2 | Maurice A. Ferre Park | Pick up 6 | Edgewater > Maurice A. Ferre Park | 5.1 | 2.1 | 20:12 | 9 |
| 3 | MiMo District | Drop off 6 | Maurice A. Ferre Park > Edgewater > Biscayne / 36th Street > MiMo District | 15.8 | 6.5 | 20:30 | 3 |
| 4 | Wynwood | Drop off 3 | MiMo District > Biscayne / 36th Street > Midtown Miami > Wynwood | 12.9 | 5.0 | 20:45 | 0 |
| 5 | Overtown | Pick up 4 | Wynwood > Overtown | 4.2 | 1.7 | 20:51 | 4 |
| 6 | Grapeland Heights | Pick up 3 | Overtown > I-95 / I-395 > SR 836 / 27th Avenue > Grapeland Heights | 11.9 | 5.8 | 21:05 | 7 |
| 7 | Miami Airport Station | Drop off 4 | Grapeland Heights > Miami Airport Station | 4.2 | 1.7 | 21:11 | 3 |
| 8 | Blue Lagoon Offices | Drop off 3 | Miami Airport Station > Blue Lagoon Offices | 5.4 | 2.2 | 21:19 | 0 |

#### V5: starts at Miami Airport Station, 37.3 km, 119.8 min

| Stop | Zone | Action | Path | Drive (min) | km | Arrival | Load after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Grapeland Heights | Pick up 2 | Miami Airport Station > Grapeland Heights | 4.2 | 1.7 | 20:04 | 2 |
| 2 | Little Havana West | Pick up 1 | Grapeland Heights > SR 836 / 27th Avenue > Little Havana West | 8.2 | 3.2 | 20:14 | 3 |
| 3 | Ballpark District | Pick up 7 | Little Havana West > SR 836 / 27th Avenue > Ballpark District | 10.2 | 4.2 | 20:27 | 10 |
| 4 | Allapattah Station | Drop off 4 | Ballpark District > Health District > Allapattah Station | 11.6 | 4.8 | 20:40 | 6 |
| 5 | Wynwood | Drop off 1 | Allapattah Station > I-95 / I-195 > Wynwood | 10.0 | 3.8 | 20:52 | 5 |
| 6 | Midtown Miami | Pick up 1 | Wynwood > Midtown Miami | 3.2 | 1.2 | 20:57 | 6 |
| 7 | Venetian Islands | Drop off 1 | Midtown Miami > Biscayne / 36th Street > Edgewater > Venetian Islands | 11.4 | 5.1 | 21:11 | 5 |
| 8 | Lincoln Road | Drop off 3 | Venetian Islands > Lincoln Road | 5.5 | 2.7 | 21:18 | 2 |
| 9 | Ocean Drive | Pick up 2 | Lincoln Road > Ocean Drive | 3.8 | 1.6 | 21:24 | 4 |
| 10 | South Pointe Park | Pick up 2 | Ocean Drive > South Pointe Park | 5.4 | 1.9 | 21:31 | 6 |
| 11 | Fifth and Alton | Drop off 3 | South Pointe Park > Fifth and Alton | 3.9 | 1.4 | 21:37 | 3 |
| 12 | Flamingo Park | Pick up 2 | Fifth and Alton > Flamingo Park | 3.5 | 1.5 | 21:43 | 5 |
| 13 | Convention Center | Drop off 3 | Flamingo Park > Lincoln Road > Convention Center | 4.6 | 1.7 | 21:50 | 2 |
| 14 | Mid-Beach | Drop off 2 | Convention Center > Mid-Beach | 6.3 | 2.6 | 21:58 | 0 |

