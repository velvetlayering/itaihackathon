# Defense guide

Limits from the task: **at most 10 minutes** for the presentation and **5 minutes** for questions.
Timing is strict, and the prototype demo is mandatory. Every member must be there in person. The
plan below takes 9:30, so there are 30 seconds in reserve.

The project has 4 modules, and the team adds the role of the fifth member. Give this member a part
of the talk as well. The plan below names only the four modules. A member who did not contribute
must be named as inactive on the responsibilities slide.

## Before the defense

- [ ] Submit `TeamName.PDF` to Moodle before **08:50 on 3 December 2026** (one member does this).
- [ ] The order and the rooms are announced by 10:30. Defenses start at 11:00.
- [ ] Put the project and the virtual environment on two laptops. Run the demo on both.
- [ ] Connect the laptop to power and turn off notifications and sleep.
- [ ] Test the projector. Use 100% zoom or more and check that the map labels are readable.
- [ ] Record a short video of the demo in case the live demo fails.
- [ ] Every speaker tries the questions for their module without notes.

Start the application and leave it open:

```bash
source .venv/bin/activate
python -m rebalancer serve
```

Open `http://127.0.0.1:8000`. Build one plan before your turn, so that everything is loaded.

## Plan for 10 minutes

| Time | Speaker | Content |
| --- | --- | --- |
| 0:00-0:45 | Module 2 | Problem, two metrics, responsibilities |
| 0:45-2:15 | Module 1 | Graph, traffic, A* and its heuristic |
| 2:15-3:30 | Module 2 | Jobs, constraints, Greedy, two independent checks |
| 3:30-4:45 | Module 3 | SA, Tabu, two-stage replanning |
| 4:45-8:15 | Module 4 | Live demo (steps below) |
| 8:15-8:50 | Module 2 | Results on 1000 cases |
| 8:50-9:30 | Module 1 | Pros & cons, future work, GitHub link |

## Demo steps (3:30)

With the settings below, plans and distances should be the same each time. Running times depend
on the computer. Results may differ with another Python version or after a code change, so
rehearse on the laptop that you will use.

### Part 1: shared benchmark (1:15)

1. **Live simulation**: group *Benchmark: easy*, scenario `easy_night_s11`, algorithm *Simulated
   Annealing*, seed `1`. Select **Build plan** (about 2-3 s).
2. Show the results: official score **17.6**, distance **17.6 km**, longest van time **44.8 min**,
   0 missing and 0 not collected. The baseline Greedy of the benchmark scores 45.3.
3. Scroll to the allocation plan and to one route sheet. Point at *Unload* at the depot and at
   *Collect ... low-battery*.
4. Select **Step 1 min** five times, until the clock shows **22:05**. `v1` is now between `s007` and
   `s002`.
5. Choose the road `s002 (business) to s007 (leisure)` and select **Close road**. `v1` turns back.
   The distance grows from **17.6 to 20.7 km**. The full replan finds nothing better, so the vans
   keep the detour.

   *Say:* "The system uses a new plan only when it is better. Closures are our extension. The
   official score belongs to the plan without closures."

### Part 2: real road graph (1:30)

1. Group *Miami road demo*, scenario *Miami: evening rush after a match*, **5** vans, seed `1`,
   Simulated Annealing. Turn on **Scripted closures** and leave **Random accidents** off. Select
   **Build plan** (about 3-5 s). The plan has **138.1 km** and **117.6 min**.
2. Set the speed to **5 min/s** and select **Play**.
3. **20:12**: NW 7th Street West closes and V5 turns back. The full replan shortens the remaining
   distance from **142.8 to 117.6 km**.
4. **20:30**: the Venetian Causeway closes and V4 turns back. The remaining distance falls from
   **118.5 to 107.3 km**. Select **Pause** and show the comparison table and the load chart.
   No load is above 10.
5. *Say how it ends:* "At 21:52 all deficits are covered: 159.8 km in 112.1 minutes. The deadline
   is 22:00."

### Part 3: no full solution (0:45, skip it if you are late)

1. In the same scenario, turn **Scripted closures** off and select **Build plan** again.
2. Without playing, choose `Rickenbacker Causeway: Rickenbacker Toll Plaza to Virginia Key Beach`
   and select **Close road**.
3. Show *Zones the plan cannot fully serve*. Virginia Key Beach is cut off and stays 2 scooters
   short. Two other zones keep 1 extra scooter each, because the scooters cannot reach it.

   *Say:* "The plan is partial, and the system gives a reason for every scooter left."

### If something goes wrong

| Problem | What to do |
| --- | --- |
| The page does not answer | Restart `python -m rebalancer serve`, reload, build the plan again |
| Port 8000 is busy | `python -m rebalancer serve --port 8010` and open that port |
| The numbers differ | Check the scenario, algorithm, seed, vans and both check boxes |
| A plan takes too long | Show the saved results in the *Algorithm benchmark* view |
| Nothing works | Play the video and show `docs/results/shared_selected.md` |

## Questions for everyone

**Which algorithms are from the course?**
A*, Greedy, cheapest insertion, the 2-opt idea, Simulated Annealing, Tabu Search and random restarts.
We also use small supporting techniques, such as random accident times (Poisson process). They do
not replace the planning algorithms.

**Did you use an LLM?**
Answer truthfully. LLMs are allowed, but every member must understand their part. Lecture 1 counts
the use of an LLM without understanding the result as academic misconduct. Agree on one honest
answer that says what it was used for and how you checked the result.

**Why are some benchmark cases not complete?**
In `hard/daytime` there are 128 fewer charged scooters than the targets need, so no plan can cover
them all. In many night cases, the planner also leaves work undone because of time, distance or
capacity limits. This does not prove that a complete plan is impossible.

**Is your result optimal?**
We cannot claim that. On small tasks, the tests compare SA and Tabu with an exact search, and both
find the optimum. On large tasks, the optimum is unknown.

**What exactly is better than the baseline?**
All scores come from the official evaluator (one run per case, seed 1). The mean score is 4642.9 for
the benchmark Greedy, 3112.4 for our Greedy, 2215.7 for SA and 2202.0 for Tabu. Each of our
algorithms is better than the benchmark Greedy in 992 of 1000 cases, equal in 8 and never worse.
Always say whether you mean an average over all cases or one case.

**What is your weakest result?**
Night cases with collection. SA is complete in 16 and Tabu in 17 of the 82 medium night cases. In
the 82 hard night cases, neither has a complete plan. Both still beat the benchmark Greedy in all of
them. We do not know how much of this work is possible at all.

## Module 1: city and simulation

**Why A* and not uniform-cost search?** Both find the fastest path here. For all pairs of Miami
zones, A* expands 42-49% fewer nodes, depending on the slot.

**Why is the heuristic admissible?** It divides the straight-line distance by the best effective
speed on the current map. No road covers straight-line distance faster, so `h` never overestimates
the time.

**Is it also consistent?** Yes. It follows from the triangle inequality. The tests check every road
for three different road states and compare all A* times with Floyd-Warshall.

**What happens when traffic changes?** We create a new `PathFinder` with a copy of the new road
state, so old paths are not reused.

**Why does the van turn back on a closed road?** An accident ahead blocks the road, so the van cannot
pass. The model always sends it back. It does not know where exactly on the road the accident is.

**Are traffic and distances real?** The place names and the general layout are real. Coordinates are
approximate. Road lengths, speeds, traffic, accident rates and demand are our estimates.

**Is there A* in the benchmark if it has only straight lines?** Yes, but there the direct link is
always the fastest, so A* is not a challenge. It becomes useful after a link is closed and on the
Miami road graph.

## Module 2: planning model and benchmarks

**Why do you store jobs and not only routes?** A job moves the same number of scooters out of one zone
and into another. So moves cannot break the totals. We check only order, capacity, limits and
reachability.

**How do you handle an imbalance above the van capacity?** Several jobs share it. They may belong to
different trips and different vans.

**Why distance first and time second?** The brief asks to minimise the total distance of all vans. The
longest van time is the second metric, so it breaks ties. In the benchmark, the case file defines
the score, and it does not include time. The shift length is a hard limit.

**A* minimises time, but the goal is distance. Is this a conflict?** It is a compromise. On each leg,
traffic decides the path, as the brief asks. The optimiser then chooses the order and the van to
reduce the length of these paths. A slower but shorter path on one leg is not considered, so the
total distance may not be the smallest possible. In the benchmark, there is no conflict, because
the speed is constant.

**How do you know that the results are correct?** Every plan in a result table passes our validator,
which recomputes it from the graph. For the benchmark, the official `evaluate` must give the same
score, distance, longest van time, missing and uncollected scooters. Any difference above 0.000001
stops the run.

**Did you tune the parameters on the benchmark?** No. We tuned them on separate random Miami tasks.

**Who created the benchmark?** Another team. We use its cases, evaluator and two baselines without
changes, and we name that team on our slide. The adapter, the solvers and the road closures on
benchmark cases are ours.

**Why does the benchmark have other rules than the brief?** It is a common model for comparing teams.
For example, it has a depot and no roads. We keep its rules, and we use Miami to show roads,
traffic and closures. Its README says that it is not an official data set from the instructors.

**Why is your Greedy worse than SA and Tabu?** It never changes an early choice. SA and Tabu start
from the Greedy plan and can change all of it.

## Module 3: optimization and replanning

**How does SA leave a local optimum?** It accepts a worse plan with probability `exp(-delta / T)`. `T`
falls from 2.5 to 0.03, so the search explores first and exploits later. We also use up to four
independent runs (restarts).

**What is tabu in your Tabu Search?** The ids of the jobs that the last moves changed. They are locked
for 3 iterations. A move that gives a new best plan is always allowed (aspiration).

**Why did you change the first version of Tabu?** A test against the exact optimum found a problem. Our
first guess, a wrong tenure, was wrong: changing it did not help. Equal-cost moves and random kicks
solved it. With kicks of 12 moves, all 80 runs on 8 small tasks reached the optimum.

**Which is better, SA or Tabu?** It depends on the case. SA has the lower score in 423 cases, Tabu in 410, and 167
are ties. SA wins more often on easy and medium cases, and Tabu on hard cases. This is one run per
case, and the two methods do not use equal computing time.

**Why not a genetic algorithm or ACO?** Both could work and are in our future work. We chose two
methods that share the same moves and the same model. This made the comparison and the testing
simpler.

**Why two stages of replanning?** Drivers need an instruction at once. In our measurements, the detour
took from less than 1 ms to about 150 ms. The full replan then looks at all vans, which took from
about 0.2 s to a few seconds. The simulation waits while this happens.

**Can a replan make things worse?** Compared with the detour, no: it is accepted only if it is better.
Compared with the plan before the closure, yes, because the closure itself can make the work longer.

**Can a van be late after a closure?** New tasks must fit into the limits. But a van that is already far
away may need longer just to get to the next place or back to the depot, so it can be late.

## Module 4: API and interface

**What runs in the browser?** Only drawing and controls. Python plans and simulates, so the rules
exist in one place.

**Does the animation speed change the result?** No. The engine calculates the exact times of events.
Tests run the same plan with different time steps and get the same result.

**What happens if two requests arrive together?** The page sends the requests of one simulation in
order, and the server has a lock for each simulation. Answers for an old plan are ignored.

**Which type of agent is the system?** A utility-based agent. It compares plans by cost. The
environment is sequential and dynamic, and future road events are unknown.

**Could an operator use it now?** No, it is a prototype. It has no real data, accounts, database
or connection to the vans.

**What about accessibility?** Everything works with a keyboard, and the map has a text version in
tables. Colour is never the only sign. We did not test it with a screen reader.
