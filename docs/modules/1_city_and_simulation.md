# Module 1: city and simulation

**Folders:** `rebalancer/city/`, `rebalancer/simulation/`
**Tests:** `tests/test_city.py`, `tests/test_simulation.py`
**Course topics:** weeks 5 and 6 (informed search, heuristics, A*), week 3 (agents, dynamic
environments)

## What it does

| File | Purpose |
| --- | --- |
| `city/miami.py` | Simplified real Miami: 43 zones, 10 junctions, 92 roads |
| `city/traffic.py` | Travel time by slot, road type and jam; closures |
| `city/pathfinding.py` | A* for one fixed state of the roads |
| `simulation/engine.py` | Vans on the map, stops, U-turns, events, calls to the replanner |
| `simulation/accidents.py` | Rare random accidents that cause jams |
| `simulation/demand.py` | Customer trips and target numbers of scooters |
| `simulation/day.py` | Four slots in a row, with and without rebalancing |

## What you must be able to explain

1. **A*.** `f = g + h`. `g` is the travel time so far. `h` is the straight-line distance to the goal
   divided by the best effective speed on the map. The effective speed of a road is the
   straight-line distance between its ends divided by its current travel time.
2. **Why `h` is admissible.** No road covers straight-line distance faster than the best effective
   speed. So the straight-line distance to the goal divided by this speed never exceeds the real
   time.
3. **Why `h` is consistent.** For a road from `a` to `b`, the triangle inequality gives
   `line(a, goal) <= line(a, b) + line(b, goal)`. Divide by the best speed: `line(a, b)` divided by
   it is at most the time of the road. So `h(a) <= cost(a, b) + h(b)`. This is why a closed node
   never has to be opened again.
4. **Traffic.** Time = length / free speed x slot multiplier x jam multiplier. It is constant within
   a slot until an event happens. `PathFinder` copies the road state, so after every change we
   create a new one.
5. **Simulation.** The engine jumps to the next end of a road, end of a stop or road event. The
   result does not depend on the animation step.
6. **Closure.** A van on the closed road returns to the place from which it entered. Both the way
   in and the way back count in distance and time. Other vans never enter the closed road.
7. **Accidents.** They are drawn from a Poisson process before the simulation, so the same seed gives
   the same accidents. The road becomes 3 times slower and the touching roads 1.5 times slower for
   20-45 minutes. An accident does not close the road.

## Assumptions to say openly

- Coordinates are approximate, and road length = straight line x detour factor.
- Speeds, multipliers, accident rates and demand weights are our assumptions, not measured data.
- Traffic is the same in both directions.
- Customers do not ride while the vans work. The benchmark has no customer trips at all.
- Accidents and closures can make a van late after a replan, because it may already be far away.

## Ideas for further work

- [ ] Direction-dependent rush hours (into the center in the morning, out in the evening)
- [ ] Traffic that changes within a slot
- [ ] A closure that ends automatically after a given time
- [ ] Customer trips while the vans are working
- [ ] More zones and roads on the map

Run `python -m pytest tests/test_city.py tests/test_simulation.py` after every change.
