# Information for the presentation

This is the material for the slides, written as full paragraphs so that the team can shorten it.
Each section matches one slide or one topic. The sections marked **required** are on the list of
required content in the task. Text in `[square brackets]` must be filled in by the team.

All results were computed on an Apple M4 computer with Python 3.13. The full tables are in
`docs/results/`. Copy numbers only from there or from this file. After any change in the solvers,
create the results again and update the slides.

## 1. Title

**Smart Rebalancing and Routing of Shared Scooters.** Team `[team name]`, members
`[names and IU emails]`. Introduction to AI, Innopolis University, Fall 2026.

## 2. Problem

People do not bring shared scooters back to where they took them. In the morning, scooters leave
residential areas and gather near transit and universities. During the day they move to the
center, and in the evening they go back. So some zones have too many scooters while others have
none, and customers cannot find one. The operator has a few vans that move scooters between zones
before the next part of the day starts.

The system must answer four connected questions. Which van visits which zones? How many scooters
does it take or leave at each stop? In which order does it visit the zones? Which roads does it use?
A road can also close while the vans are already driving. This is a vehicle routing problem with
pickups and deliveries, with the travelling salesman problem inside it. The number of possible plans
grows extremely fast, so checking all of them is not practical for large tasks.

There are two final metrics. The first is the longest time among all vans, and the second is the
total distance of all vans. The main goal is to resolve all imbalances. Then we minimise distance,
and use the longest van time only to choose between plans of equal distance.

## 3. Responsibilities (required)

There are four modules, and the team adds the role of the fifth member. Describe what each person
**really** did, including changes made after the first version. Name any inactive member on this
slide. The task requires it.

| Member | Area | Content of the area |
| --- | --- | --- |
| `[name]` | Module 1: city and simulation | Road graph, traffic, A*, accidents, van movement, full day |
| `[name]` | Module 2: planning and benchmarks | Job model, Greedy, validator, shared benchmark, reports |
| `[name]` | Module 3: optimization | Moves, Simulated Annealing, Tabu Search, replanning |
| `[name]` | Module 4: API and interface | API, map, live simulation, result views |
| `[name]` | `[role of the fifth member]` | `[what this member did]` |

Agree with the team how you name the use of LLMs. The course allows LLMs, but every member must
understand their part and explain it.

## 4. System overview

A scenario describes the zones, the current and target numbers of scooters, the vans and their
limits. A* calculates the best path between all places that matter. Greedy quickly builds a first
plan, and Simulated Annealing or Tabu Search improves it. A validator checks the result. For
benchmark cases, the official evaluator checks it as well. Then the simulation moves the vans along
the plan. If a road changes, a replanner updates the remaining work.

The dispatcher is a **utility-based agent** (week 3): it compares plans by cost and takes the best
one it finds. Its PEAS description:

- **Performance measure:** missing and uncollected scooters, total distance, longest van time, and
  keeping all limits
- **Environment:** city graph, zones, scooters, vans, traffic and closures
- **Actuators:** instructions to the vans: route, pickup, drop-off and collection
- **Sensors:** van positions and loads, scooter counts in zones, road events

The environment is sequential, because each stop changes what is possible later. It is dynamic,
because roads can change while the vans drive. The planner fully knows the current state but not the
future road events. One program controls all vans, so we model it as a single agent.

## 5. City graph and traffic

Our Miami map is a weighted graph of 53 places (43 zones and 10 junctions) and 92 two-way roads.
The place names and the general layout come from the real city. The coordinates are approximate. A
road length is the straight-line distance times a detour factor for its type, so it is an estimate
and not a measurement. The bay makes this map good for a demo: if a bridge closes, the detour is
long and easy to see.

The weight of an edge is its travel time: `length / free speed x slot multiplier x jam multiplier`.
Every road is a highway, causeway, arterial or local road. Each type has its own free speed and its
own multiplier for morning, daytime, evening and night. For example, a highway takes 2.2 times
longer in the evening than at night. These values follow the usual shape of city traffic. They are
our assumptions and not measured data.

Random accidents are rare: in the daytime, about one per hour on the whole map. An accident makes
its road 3 times slower and the touching roads 1.5 times slower for 20-45 minutes. The seed decides
when and where accidents happen, so a demo can be repeated exactly. A closure is different: it
removes a road from the graph completely.

## 6. A* path search (required: algorithm)

A* always expands the node with the lowest `f(n) = g(n) + h(n)`. `g(n)` is the real travel time from
the start, including traffic and accidents. `h(n)` estimates the remaining time: the straight-line
distance to the goal divided by the best *effective speed* on the current map. The effective speed
of a road is the straight-line distance between its ends divided by its current travel time.

**Admissible:** no road covers straight-line distance faster than the best effective speed, so `h`
never overestimates the remaining time. **Consistent:** the triangle inequality gives
`h(a) <= cost(a, b) + h(b)` for every road. That is why the path is optimal when A* takes the goal
from the queue, and closed nodes never have to be opened again.

The tests check both properties for three different road states. They also compare every A* travel
time with the Floyd-Warshall algorithm. On Miami, A* expands 42-49% fewer nodes than uniform-cost
search, depending on the time of day, and finds equally fast paths.

## 7. Planning model

We store a plan as **jobs**: "take `q` scooters from zone A to zone B". In a van route, `+id` is the
pickup of a job and `-id` is its drop-off. Neighbouring actions at the same place become one stop.
This is an **indirect representation** (week 10). The list of tokens is the genotype. The real route
with stops and quantities is the phenotype.

This model keeps the numbers of scooters correct: each job removes and adds the same number. So a
move of the search cannot lose or create scooters. It is enough to check that every pickup comes
before its drop-off, the van is never overloaded, all limits are kept and every place can be
reached. If one zone needs more scooters than one van can carry, several jobs share the work. They
can belong to different vans.

The cost of a plan is `M x missing + C x uncollected + distance`. On Miami, `M` is 1000, so one
missing scooter costs more than any realistic detour. In practice, the order of the goals is: first
move all scooters, then reduce distance, then reduce the longest van time. In the benchmark, `M` is
100 and `C` is 50, and this cost is exactly the official score.

A* chooses the fastest path for each leg, and the optimiser then minimises the total length of these
paths. This joins two requirements of the brief: traffic affects the paths, and the total distance
is the goal. It is a compromise: a path that is slower but shorter is not considered.

If not everything can be done, the system still gives a partial plan. For every scooter left, it
gives one of four reasons: the zone is cut off, there is no matching surplus or deficit, no way was
found within the limits, or the scooter stays on board. "No way was found" does not prove that no
way exists.

## 8. Greedy (required: algorithm)

Greedy builds the first plan and is our simple baseline. First, it repeatedly joins the nearest
surplus and deficit zones into jobs. A job is never larger than one van load. Then it adds the jobs
one by one with **cheapest insertion** (tutorial 6). Each job goes to the van and the positions
that add the least distance. If two options add the same distance, the one with the earlier finish
of that van wins.

Greedy usually needs only a few hundredths of a second, but it never changes its earlier choices.
This is the weakness from the lecture: the best local choice does not always give the best overall
result. For this reason, we use it as the starting point for SA and Tabu Search.

## 9. Simulated Annealing (required: algorithm)

Simulated Annealing changes the current plan with random moves. It moves jobs or single stops,
reverses parts of a route (the 2-opt idea), exchanges drop-off zones, splits and merges jobs, and
rebuilds the work of one zone. Moves that break a rule are rejected at once.

A better plan is always accepted. A worse plan is accepted with probability `exp(-delta / T)`,
where `delta` is the increase in cost. The temperature `T` falls geometrically from 2.5 to 0.03. At
first, the search **explores** different plans. Later, it mostly **exploits** the good ones. We divide
100,000 iterations between 4 independent runs and keep the best result. These **random restarts**
(week 5) reduce the effect of one unlucky run.

## 10. Tabu Search (required: algorithm)

Tabu Search uses the same moves, but chooses between them in a different way. In each iteration, it
creates 60 random candidates and takes the best allowed one, even if it is worse than the current
plan. The jobs changed by this move are **tabu** for the next 3 iterations, so the search cannot
immediately undo its work. **Aspiration** allows a tabu move that gives a new best plan. There are
1,500 iterations.

Our tests compare the results with an exact search on small tasks. They showed that our first Tabu
Search often got stuck. Our first guess was the tabu tenure, but changing it did not help. Two other
changes did: allowing moves of equal cost, and making 12 random moves after a return to the best
plan. After that, all 80 test runs on 8 small tasks found the exact optimum. This checks the method
on small tasks, but does not guarantee the optimum on large ones.

## 11. Dynamic replanning

**Stage 1, immediate detour.** If a van is on the closed road, it turns back to the previous place.
The extra way counts in its distance and time. A* finds new paths that avoid the closed road, and the
stops stay the same. They change only if the old plan has become impossible, for example because
of the deadline. In our measurements, this stage took between less than 1 ms and about 150 ms.

**Stage 2, full replan.** The optimiser starts from the real positions, loads, remaining times and
distances of **all** vans, and can move work between them. It uses 30% of the normal iterations. In
our measurements, this took from about 0.2 s to a few seconds, depending on the task. The system
uses the new plan only if its cost is lower, or if the cost is equal and the longest van time is
shorter. So stage 2 never makes the planned result worse than the detour. Compared with the plan
before the closure, the result can still be worse, because the closure made the work harder.

**Example for the slide** (Miami, evening rush, SA, seed 1, 5 vans). The first plan has 138.1 km and
117.6 min. At 20:12, NW 7th Street West closes and V5 turns back. The full replan shortens the
remaining distance from 142.8 to 117.6 km. At 20:30, the Venetian Causeway closes and V4 turns back.
The remaining distance falls from 118.5 to 107.3 km. At 21:00, the first road opens again, and the
full replan finds nothing better. The work ends at 21:52, before the deadline at 22:00. The final
result is 159.8 km and 112.1 min, and all deficits are covered.

## 12. Benchmark and its rules

We use the shared benchmark, which **another team created**: `[name of the team]`. It has 1000
cases: 331 easy, 330 medium, 330 hard and 9 edge cases. Its README says that the data is synthetic
and that it is a proposed common model, not an official data set from the instructors.

| Level | Stations | Vans | Capacity | Distance limit per van | Shift |
| --- | ---: | ---: | ---: | ---: | ---: |
| Easy | 8 | 2 | 8 | 40 km | 120 min |
| Medium | 24 | 3 | 12 | 60 km | 150 min |
| Hard | 64 | 5 | 16 | 90 km | 180 min |

The benchmark uses straight-line distances and a speed of 30 km/h. Every van starts at one depot
and must return there. Each pickup, drop-off, collection or unloading takes 0.5 minutes per scooter.
Night cases also require low-battery scooters to be brought to the depot. **Score = 100 x unmet
target + 50 x uncollected + distance in km**, and lower is better.

Our algorithms are the same for Miami and for the benchmark. An adapter reads the rules of each case
and joins every pair of places with a direct road. So our distances match the benchmark, and
roads can also be closed in the live simulation. **Closures are our extension**, and the official
score belongs to the plan without them. The benchmark rules differ from the brief, for example
in van capacity. We did not change them, because the scores of the teams would then not be
comparable.

Every plan in the result tables passes two independent checks: our validator and the official
`evaluate` function. Score, unmet target, uncollected scooters, distance and longest van time must
match. A difference above 0.000001 stops the run. We tuned the parameters on separate random Miami
tasks, not on the benchmark.

## 13. Benchmark results (required)

### All 1000 cases

Mean official score per case, lower is better:

| Method | All 1000 | Easy (331) | Medium (330) | Hard (330) | Edge (9) | Best or tied (cases) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Do nothing (benchmark) | 13021.5 | 3048.3 | 9234.7 | 27160.2 | 244.4 | 5 |
| Greedy (benchmark) | 4642.9 | 38.3 | 1558.8 | 12469.2 | 113.3 | 8 |
| Our Greedy | 3112.4 | 22.6 | 701.0 | 8704.7 | 113.1 | 13 |
| Simulated Annealing | 2215.7 | 19.6 | 234.5 | 6456.8 | 113.1 | 590 |
| Tabu Search | 2202.0 | 19.6 | 244.6 | 6405.4 | 113.1 | 577 |

Other mean values over all 1000 cases. The two final metrics from the brief are distance and longest
van time:

| Method | Unmet target | Uncollected | Distance (km) | Longest van time (min) | Runtime (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Do nothing (benchmark) | 112.54 | 35.36 | 0.0 | 0.0 | 0.000 |
| Greedy (benchmark) | 36.09 | 17.06 | 181.0 | 138.5 | 0.006 |
| Our Greedy | 16.13 | 26.81 | 158.9 | 132.1 | 0.015 |
| Simulated Annealing | 12.76 | 16.38 | 121.1 | 120.2 | 7.016 |
| Tabu Search | 13.11 | 15.42 | 119.8 | 120.0 | 5.884 |

SA and Tabu have a mean score **52%** and **53%** lower than the benchmark Greedy. For our Greedy, it is
**33%** lower. The mean score depends mostly on hard cases, because missing scooters cost a lot.
So also show the levels separately. SA is 49% lower on easy, 85% on medium and 48% on hard cases. For
Tabu, the values are 49%, 84% and 49%.

**Each** of our three algorithms beats the benchmark Greedy in 992 of 1000 cases and gets the same
score in the other 8. It is never worse. The 8 equal results are all edge cases.

**SA or Tabu?** Neither is better everywhere. SA has the lower score in 423 cases and Tabu in 410. In
167 cases, the score is equal. SA wins more often on easy cases (110 to 63, with 158 ties) and on medium
cases (192 to 138). Tabu wins more often on hard cases (209 to 121). This is one run per case
with seed 1. The two methods do not use equal computing time, so do not claim that one of them is
better in general.

**What is complete.** On all easy cases and all medium daytime, evening and morning cases, SA and Tabu
cover every target and collect every required scooter. In all 83 hard daytime cases, 128 scooters
must stay missing, because there are not enough of them. SA and Tabu always reach this lower bound.
In hard evening cases, SA is complete in 81 and Tabu in all 82 of 82 cases. In hard morning cases,
SA is complete in 81 and Tabu in 82 of 83 cases.

**Our weak point is night cases with collection.** In the 82 medium night cases, SA is complete in 16
and Tabu in 17. In the 82 hard night cases, neither has a complete plan. On average, SA leaves 25.28
missing and 188.79 uncollected scooters there, and Tabu leaves 29.39 and 176.89. Both still beat the
benchmark Greedy in every one of these cases. We do not know how much of this work is possible at all
within the limits.

**About the numbers.** "Best or tied" counts the cases in which a method has the lowest score of all
five methods. The values add up to more than 1000 because of ties. We ran 8 processes in parallel, so
the runtimes are longer than in a single run. The slowest SA or Tabu run took 20.3 s, and the whole
run of 1000 cases took 27 minutes. The file `docs/results/shared_cases.csv` has the result of every
case.

### Twelve selected cases

We chose one case per level and period, always with input seed 11. For SA and Tabu, the table shows
the **best of 5 runs**. Our Greedy has no randomness, and the benchmark Greedy also needs only one
run. `docs/results/shared_selected.md` also has the mean and the standard deviation. For fairness,
show these next to the best results. The file has four full allocation plans and route sheets:
`easy_morning_s11`, `easy_night_s11`, `medium_daytime_s11` and `hard_evening_s11`. The command
`python -m rebalancer plan <case>` creates them for any other case.

Official score, with unmet target / uncollected scooters in brackets:

| Case | Benchmark Greedy | Our Greedy | SA, best of 5 | Tabu, best of 5 |
| --- | ---: | ---: | ---: | ---: |
| `easy_morning_s11` | 36.2 (0 / 0) | 21.2 (0 / 0) | 16.5 (0 / 0) | 16.5 (0 / 0) |
| `easy_daytime_s11` | 42.4 (0 / 0) | 30.6 (0 / 0) | 26.3 (0 / 0) | 26.4 (0 / 0) |
| `easy_evening_s11` | 30.0 (0 / 0) | 22.4 (0 / 0) | 20.1 (0 / 0) | 20.1 (0 / 0) |
| `easy_night_s11` | 45.3 (0 / 0) | 19.7 (0 / 0) | 17.6 (0 / 0) | 17.8 (0 / 0) |
| `medium_morning_s11` | 462.4 (3 / 0) | 99.7 (0 / 0) | 70.9 (0 / 0) | 71.9 (0 / 0) |
| `medium_daytime_s11` | 465.7 (3 / 0) | 95.4 (0 / 0) | 67.2 (0 / 0) | 68.4 (0 / 0) |
| `medium_evening_s11` | 767.7 (6 / 0) | 106.5 (0 / 0) | 70.6 (0 / 0) | 65.2 (0 / 0) |
| `medium_night_s11` | 4667.3 (32 / 26) | 3069.1 (0 / 58) | 390.1 (0 / 5) | 393.0 (0 / 5) |
| `hard_morning_s11` | 4854.7 (45 / 0) | 3252.5 (29 / 0) | 271.4 (0 / 0) | 264.2 (0 / 0) |
| `hard_daytime_s11` | 17846.4 (175 / 0) | 13106.5 (128 / 0) | 13008.6 (128 / 0) | 12987.2 (128 / 0) |
| `hard_evening_s11` | 5158.8 (48 / 0) | 2160.6 (18 / 0) | 245.0 (0 / 0) | 248.5 (0 / 0) |
| `hard_night_s11` | 22188.2 (128 / 181) | 18115.7 (25 / 305) | 12408.5 (24 / 194) | 12255.6 (21 / 197) |

The two final metrics from the brief for the best plans. The last two columns show the variation between the 5 runs:

| Case | SA: distance (km) | SA: longest van time (min) | Tabu: distance (km) | Tabu: longest van time (min) | SA score, mean ± std | Tabu score, mean ± std |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `easy_morning_s11` | 16.5 | 57.0 | 16.5 | 57.0 | 16.5 ± 0.0 | 16.5 ± 0.0 |
| `easy_daytime_s11` | 26.3 | 87.6 | 26.4 | 87.8 | 26.3 ± 0.1 | 26.4 ± 0.0 |
| `easy_evening_s11` | 20.1 | 66.1 | 20.1 | 66.1 | 20.1 ± 0.0 | 20.2 ± 0.1 |
| `easy_night_s11` | 17.6 | 44.8 | 17.8 | 42.7 | 17.8 ± 0.2 | 18.0 ± 0.2 |
| `medium_morning_s11` | 70.9 | 137.8 | 71.9 | 134.1 | 74.5 ± 2.6 | 74.8 ± 2.0 |
| `medium_daytime_s11` | 67.2 | 116.9 | 68.4 | 139.1 | 69.5 ± 1.3 | 70.4 ± 1.6 |
| `medium_evening_s11` | 70.6 | 146.3 | 65.2 | 112.3 | 72.6 ± 1.7 | 67.0 ± 1.7 |
| `medium_night_s11` | 140.1 | 148.1 | 143.0 | 149.6 | 499.5 ± 106.2 | 509.1 ± 96.7 |
| `hard_morning_s11` | 271.4 | 164.9 | 264.2 | 175.9 | 282.0 ± 10.7 | 289.8 ± 19.3 |
| `hard_daytime_s11` | 208.6 | 179.4 | 187.2 | 179.3 | 13016.3 ± 5.7 | 13001.8 ± 8.5 |
| `hard_evening_s11` | 245.0 | 179.0 | 248.5 | 168.1 | 249.0 ± 3.3 | 252.8 ± 4.1 |
| `hard_night_s11` | 308.5 | 179.9 | 305.6 | 179.2 | 12954.4 ± 295.1 | 12658.1 ± 296.7 |

In `hard_daytime_s11`, 128 unmet scooters is the minimum possible: there are 128 fewer charged
scooters than the targets need. Both SA and Tabu reach this number, so only the distance can still
be improved. In `hard_night_s11`, all plans leave some work undone.

### Miami with road closures

These three scenarios are ours and **not part of the benchmark**. "Before" is the best plan without
events. "After" is the same plan simulated with the scripted closures.

| Scenario | Method | Missing, before | Distance, before (km) | Longest van time, before (min) | Missing, after | Distance, after (km) | Longest van time, after (min) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Quiet night | Greedy | 0 | 109.4 | 120.5 | 0 | 126.0 | 118.9 |
| Quiet night | SA | 0 | 77.7 | 113.8 | 0 | 91.7 | 118.2 |
| Quiet night | Tabu | 0 | 78.9 | 116.9 | 0 | 93.0 | 121.3 |
| Before the evening | Greedy | 0 | 144.2 | 119.5 | 0 | 167.3 | 119.7 |
| Before the evening | SA | 0 | 100.4 | 106.1 | 0 | 132.1 | 110.7 |
| Before the evening | Tabu | 0 | 95.2 | 109.5 | 0 | 141.2 | 117.5 |
| Evening rush | Greedy | 2 | 182.3 | 119.1 | 7 | 180.8 | 119.8 |
| Evening rush | SA | 0 | 136.8 | 111.2 | 0 | 156.5 | 119.9 |
| Evening rush | Tabu | 0 | 136.5 | 119.8 | 0 | 150.4 | 114.4 |

All of these simulations finished on time. Greedy does not resolve all imbalances in the evening
rush, so its distance cannot be compared directly with SA and Tabu in that scenario. Each row starts
from the best plan of that method. So the results after the closures show the whole system, not
only the quality of the replan. For example, in the second scenario, Tabu has the shortest plan before
the closures, but a longer route than SA after them. The closures were chosen by hand on roads that
our plans use, so that replanning can be seen.

## 14. Extra functionality

The judges decide about the bonus. The task accepts extra functionality of one's own team or
shared, confirmed functionality. **We do not claim the bonus for creating the benchmark**, because
another team created it. These are our own extensions:

- **Fleet size comparison.** The system solves the same scenario with 2, 3, 4 and 5 vans, so an
  operator can see how many vans are enough. In Miami, a smaller fleet is always a part of a larger
  one. For benchmark cases, these are what-if calculations, not official scores.
- **Full-day simulation.** Customer trips in each slot create a new imbalance, and the vans
  rebalance the city before the next slot. The same trip requests are replayed without vans for
  comparison. The trips are our model, not real data. Customers do not ride while the vans work.
- **Random accidents with traffic jams.** They follow the seed, so they can be repeated.
- **Road closures on benchmark cases.** The benchmark itself has no roads and no closures.

### Fleet size results

These are the best plans of SA from 3 runs per fleet size. For 3 to 5 vans, the best plan of the
smaller fleet is also a candidate, and the extra van may stay idle. Without this rule, random
differences in the search could make a larger fleet look worse.

| Scenario | 2 vans | 3 vans | 4 vans | 5 vans |
| --- | --- | --- | --- | --- |
| Miami: quiet night | 0 missing, 77.7 km, 113.8 min | 0 missing, 70.5 km, 64.3 min | same as 3 vans | same as 3 vans |
| Miami: before the evening | 2 missing, 108.2 km, 119.9 min | 0 missing, 101.3 km, 101.9 min | 0 missing, 94.0 km, 76.5 min | same as 4 vans |
| Miami: evening rush | 22 missing, 64.1 km, 116.1 min | 6 missing, 106.7 km, 116.9 min | 0 missing, 136.4 km, 119.4 min | same as 4 vans |
| `hard_evening_s11` (what-if) | 66 missing, 122.5 km, 179.8 min | 31 missing, 192.6 km, 179.3 min | 1 missing, 254.9 km, 178.2 min | 0 missing, 248.9 km, 154.7 min |

In these runs, the smallest fleet with a complete plan was 2 vans on a quiet night, 3 before the
evening and 4 in the evening rush. A plan with missing scooters often has a shorter distance because
the vans do less work, so it is not better. "Same as 4 vans" means that the search found no better
plan for 5 vans. It does not prove that a better one does not exist.

### Full-day results

The day has 180 scooters, SA and random accidents. A trip is lost if there is no free scooter in its
zone. We replay the same 690 trip requests with and without the vans.

| Day | Lost without vans | Lost with 2 vans | Lost with 3 vans | Lost with 5 vans |
| --- | ---: | ---: | ---: | ---: |
| Day 1 | 167 | 126 | 122 | 116 |
| Day 2 | 168 | 107 | 104 | 103 |
| Day 3 | 179 | 112 | 90 | 89 |

With 3 vans, 27%, 38% and 50% fewer trips are lost on these days. On days 1 and 2, the daytime slot
has slightly more lost trips with the vans (43 instead of 41, and 43 instead of 42). The targets
are based on the types of places and do not predict exact trips, so a slot can get a bit worse. All
results come from our model of demand and cannot be used to predict the effect for a real
operator.

## 15. Extra functionality from other teams (required, because we use it)

We use the shared benchmark of team `[name of the team]` without changes: 1000 cases, the official
evaluator, and the "do nothing" and Greedy baselines. It is in the `benchmarks/` folder, and a test
checks the SHA-256 sum of every case file. The adapter, the solvers, the simulation, the interface
and the closures on benchmark cases are ours.

If you use anything else from another team, add it here.

## 16. Pros & cons (required)

**Pros**

- The same planner solves both the road model and the official benchmark.
- It finds which van does what, the quantities, the order and the paths together.
- The number of scooters is always correct, and large imbalances can be shared between vans.
- Traffic, closures and U-turns are part of the simulation.
- Replanning has two stages: a fast instruction first, then a better plan for all vans.
- If not all work is possible, the system gives a partial plan and the reasons.
- Every result is checked in two independent ways. Small tasks are compared with the exact optimum.
- The same input, seed and Python version give the same plan, so results can be repeated.
- The application works offline. All its actions can be used with a keyboard.

**Cons**

- SA and Tabu do not guarantee the optimum, and results depend on the seed. This is easiest to see in
  hard night cases.
- A* looks for the fastest path, not the shortest. The total distance may not be the smallest
  possible on a road map.
- Miami uses estimated lengths, speeds, traffic, accidents and demand, not real data.
- Traffic is constant within a slot and the same in both directions.
- The planner does not predict future closures, and customers do not ride while the vans work.
- After an accident or closure, a van that is already far away can be late.
- Plans for large cases take several seconds on one computer, and Python code is slower than
  compiled code.
- The prototype has no database, user accounts or connection to real vans. The interface was not
  tested with a screen reader.

## 17. Future work (required)

1. **Real data:** travel times, road lengths and trips from an operator or a map service, and a test
   of our assumptions against them.
2. **Better traffic:** travel times that change within a slot and depend on the direction. A* would
   then need the time when the van enters each road.
3. **Demand forecast:** target numbers of scooters predicted from past trips, with a reserve for
   uncertainty.
4. **Night cases:** new moves that exchange collection jobs and transfer jobs, and a Greedy insertion
   that compares how much penalty each minute saves.
5. **More algorithms:** a genetic algorithm with suitable crossover and Ant Colony Optimization. The
   lecture says that ACO can adapt to a graph that changes. All methods should get equal time.
6. **Distance from the optimum:** lower bounds for large cases, to estimate how much can still be
   improved.
7. **Speed:** parallel Simulated Annealing runs and a faster route evaluation.
8. **Realistic operation:** charging, scooter damage, driver breaks, closures with a known end and
   live van positions.

## 18. Source code (required)

Repository: <https://github.com/velvetlayering/itaihackathon>

The team was told that GitHub is accepted instead of GitLab. The repository must be private until
the deadline and public after it. See the [submission checklist](submission_checklist.md).

## 19. Conclusion

We built a working prototype that plans and simulates scooter rebalancing. It combines A*, Greedy,
Simulated Annealing and Tabu Search. It handles closures with an immediate detour and a full replan.
We tested it on all 1000 cases of the shared benchmark and checked each result with the official
evaluator. The Miami demo adds what the benchmark does not have: roads, traffic and accidents.
