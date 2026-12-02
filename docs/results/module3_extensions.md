# Module 3: benchmark v2 checks

Base commit: `8fe2e4991e86731a774a1bdc33d8c6fd4e4387370b96786b8c8f6001003d2936`. Python 3.14.3.

The default SA and Tabu results matched upstream exactly on four cases and two seeds per case (16 comparisons).

## Equal-time search

Five seeds per mode, 0.3 seconds per search. Greedy construction and validation are outside the search timer. Algorithm order alternates per seed. All plans passed validation, simulation and official v2 replay. Replay uses a common Greedy replanning policy outside the search timer.

| Case | Mode | Algorithm | Mean missing | Mean km | Mean search time (s) |
| --- | --- | --- | ---: | ---: | ---: |
| easy_daytime_s11 | baseline | sa | 0.00 | 8.956 | 0.3001 |
| easy_daytime_s11 | baseline | tabu | 0.00 | 10.942 | 0.3004 |
| easy_daytime_s11 | job_exchange | sa | 0.00 | 9.348 | 0.3002 |
| easy_daytime_s11 | job_exchange | tabu | 0.00 | 10.004 | 0.3002 |
| easy_night_s11 | baseline | sa | 0.00 | 9.992 | 0.3001 |
| easy_night_s11 | baseline | tabu | 0.00 | 10.408 | 0.3001 |
| easy_night_s11 | job_exchange | sa | 0.00 | 9.942 | 0.3003 |
| easy_night_s11 | job_exchange | tabu | 0.00 | 10.168 | 0.3002 |
| medium_night_s11 | baseline | sa | 0.00 | 33.650 | 0.3008 |
| medium_night_s11 | baseline | tabu | 0.00 | 31.724 | 0.3005 |
| medium_night_s11 | job_exchange | sa | 0.00 | 32.418 | 0.3016 |
| medium_night_s11 | job_exchange | tabu | 0.00 | 32.148 | 0.3006 |
| edge_closure_detour | baseline | sa | 0.00 | 4.900 | 0.3001 |
| edge_closure_detour | baseline | tabu | 0.00 | 4.900 | 0.3001 |
| edge_closure_detour | job_exchange | sa | 0.00 | 4.900 | 0.3001 |
| edge_closure_detour | job_exchange | tabu | 0.00 | 4.900 | 0.3000 |

## Parallel restarts

One and four workers ran the same 100,000 iterations and four derived restart seeds. They returned identical solutions on all three seeds. Timing includes process startup and data transfer; Greedy construction and validation are excluded.

| Workers | Mean time (s) |
| ---: | ---: |
| 1 | 9.3384 |
| 4 | 3.3609 |

## Interpretation

Compare missing scooters first, then distance and makespan, as in the v2 objective. Whole-job exchange is optional: these short runs do not establish a general quality advantage. Parallel speedup applies to independent restarts with the same seeds, not to differently seeded legacy SA. Soft deadlines and machine load affect timed results. No benchmark inputs were changed.

