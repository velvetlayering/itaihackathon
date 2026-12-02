# Defense guide

You have **up to 10 minutes** for the talk and mandatory prototype demo,
then **5 minutes** for questions. Defenses start at **11:00 on 3 December 2026**.
Every team member should be present unless officially excused. Submit
`TeamName.PDF` to Moodle before **08:50** that day.

Use [presentation notes](presentation_notes.md) for slide content and
the [submission checklist](submission_checklist.md) for the course logistics.

## Suggested 10-minute run of show

Assign the sections to the people who actually worked on them. Rehearse
speaker handoffs alongside the demo. This schedule leaves 30 seconds in reserve.

| Time | Show | Say |
| --- | --- | --- |
| 0:00–0:40 | Problem and objective | Move scooters to the stations that need them before the next period. |
| 0:40–1:15 | Team roles | Give each member's concrete contribution in one line. |
| 1:15–2:00 | Benchmark v2 model | Directed roads, period weights, van capacity and deadline. |
| 2:00–3:35 | Algorithms | A* chooses roads, Greedy constructs the initial plan, SA and Tabu improve it. |
| 3:35–4:20 | Road closures | Explain detour, repair and later improvement from the current state. |
| 4:20–7:20 | Live prototype | Solve a benchmark case, show the outputs, add a closure during the run, show the new route. |
| 7:20–8:20 | Results | Complete runs first. Give distance and longest van time, with the run settings. |
| 8:20–9:30 | Credits, Pros & Cons, Future Work | Name the external teams, state the main limitation and name the next experiment. |
| 9:30–10:00 | Reserve | Use for handoffs, projector delays or one short point about fleet comparison. |

## Set up the defense laptop

Run these commands from the repository root. Install dependencies before
the defense so the browser and server can run without internet.

~~~bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m rebalancer serve
~~~

Open <http://127.0.0.1:8000/>. If port 8000 is occupied, run
`python -m rebalancer serve --port 8137` and open <http://127.0.0.1:8137/>.
Keep the server running in its terminal. Check the browser zoom and make
sure the audience can read **Benchmark results** and **Route sheets**.

Start the rehearsal from a fresh page. The default case
`edge_closure_detour` should show **Complete**, **4.90 km**, **8.0 min** and
one reroute with **Greedy**. Keep the report page or backup files available.

## Live demonstration

### 1. Build a plan and inspect the outputs

1. Choose **edge_single_transfer** under **Benchmark case**,
   **Greedy** under **Algorithm**, and **1** under **Seed**.
2. Select **Solve case**. Show **Complete: yes**, **2.00 km** and **4.0 min**.
   The original drive is **A → X → D**.
3. Scroll to **Allocation plan** and **Route sheets**. Point to a van's
   station order, pickup and drop, path and travel times. The numbers are
   the result of running our solver and replaying its route through the
   benchmark evaluator.

### 2. Add a closure after the van starts moving

1. Set **Speed** to **1×**. In the **Road closures** panel, select **X ↔ D**.
2. Click **Start**. After the clock reaches about **0.5 min**, click
   **Pause** while the van is still on **A → X**. Pause before minute **2**,
   when it would enter **X → D**.
3. Click **Close road at current time**. The browser asks the Python planner
   to rerun with the event inserted at the current simulation minute.
   The planner receives the closure at that minute. The updated replay
   pauses at the event.
4. Point to the red closure and the revised route **A → X → C → D**.
   Show **Complete: yes**, **3.40 km**, **8.0 min**, **0 unmet** and **1
   reroute**. Click **Start** again if you have time to show the detour.
5. To repeat the demonstration, use **Clear added closures**. **Reset**
   restarts playback for the current plan and keeps its closure events.

Suggested narration:

> “The van has already entered A→X, so it finishes that edge. The next
> road X→D is now closed. Our planner builds a detour from X via C and
> updates the remaining route. We still deliver all scooters before the
> deadline.”

### 3. Optional fleet comparison

If ahead of schedule, select `medium_evening_s11`, choose **Greedy** and
click **Compare 2–5 vans**. Show the difference between available and used
vans, and compare the two-van and three-van rows. The saved example is
**32.99 km / 81.28 min** for two and **32.02 km / 48.05 min** for three.
Extra vans can stay idle. Keep this part brief.

## Backup demo and recovery

**If you miss the live closure:** click **Clear added closures** and repeat.
If time is short, use the scripted case below.

**With the server running:** select `edge_closure_detour`, choose **Greedy**
and click **Solve case**. Play the route. At minute **1**, X–D closes.
Van `v0` reaches X at minute **2**, then goes via C to D. Van `v1` follows
B→D and finishes at minute **3**. The run is complete in **8.0 min** over
**4.90 km**, with one reroute. State that the case supplies this event.

**Without the server:** prepare the backup files during rehearsal.

~~~bash
itai_demo_dir=$(mktemp -d)
python -m rebalancer plan edge_closure_detour --algorithm greedy \
  --output "$itai_demo_dir/solution.json"
python benchmarks/benchmark.py evaluate \
  benchmarks/cases/edge_closure_detour.json "$itai_demo_dir/solution.json"
printf '%s\n' "$itai_demo_dir"
~~~

Open `rebalancer/web/static/index.html` directly in the browser. Use
**Case JSON** for `benchmarks/cases/edge_closure_detour.json`,
**Solution JSON** for `solution.json`, and **Reroute log** for
`solution.reroutes.json`. This backup demonstrates playback of a verified
run. The CLI or the server is needed to show the solver making a new plan.

## Questions to prepare

### Problem and algorithms

**What is the goal?** Meet station targets under van capacity and the deadline.
For a feasible plan we want fewer unmet scooters, fewer kilometres and, for
ties, shorter time for the last van.

**Why use A* when the objective includes kilometres?** Each road has a
time and a length. A* finds the fastest route between stops on the current
graph, which helps meet the deadline. The fleet optimizer compares the
resulting kilometres across assignments and stop orders. A slower leg with
fewer kilometres may be worth considering in future work.

**How do you know the A* heuristic is admissible?** For each open road,
divide the straight-line distance between its endpoints by its travel time.
Take the maximum such effective speed. Straight-line distance to the goal
divided by that speed is a lower bound. The sum of straight-line distances
along any path is at least the direct straight-line distance.

**How does Greedy build the first plan?** Pair reachable surplus and
deficit stations, split shipments at capacity 10, and put each job where it
adds the least distance while preserving pickup before drop, capacity and
the deadline.

**How do SA and Tabu go beyond Greedy?** They try route and assignment
edits such as relocating or splitting jobs. SA sometimes accepts a worse
candidate according to its temperature. Tabu temporarily restricts recent
changes and allows an exception for a new best plan.

**Do you guarantee the optimum?** A* finds the fastest leg for the fixed
road snapshot. The route and assignment search is heuristic. The benchmark
shows feasibility and observed improvement. A known optimum would require
an exact solver or a bound on a small case.

### Simulation and benchmark

**What happens if a road closes while a van is on it?** The van completes
the edge it has already entered. The remaining graph bars new entries.
The simulator uses the van's next node and remaining drive time when
planning future stops. Cargo already picked up stays with that van.

**What are the two replanning steps?** First reroute and repair the old
remaining work where needed. Then try to improve the remaining assignment
with the selected planner. Keep the repaired plan if the second attempt
finds no improvement.

**Why not ask an idle van to help after the closure?** The v2 solution
format replays a van from the start or immediately after its previous stop.
There is no wait action to encode departure after the event. Vans that have
already finished remain idle in a replayable plan.

**What does Complete mean?** All targets are met, all submitted stops are
served and all vans are empty at the end. `makespan_minutes` is the maximum
time across vans. `distance_km` sums their kilometres. Optimizer runtime
measures CPU work and is a separate quantity.

**What does the evaluator check?** Explicit `edge_ids` connect each stop
to the previous one. The evaluator checks the route, road entry time,
deadline, station stock and van load. The reroute log separately shows when
our planner reacted to the event.

**Why is the benchmark Greedy row separate?** It provides a plan of stops
and the evaluator selects the paths. Our methods provide their own road IDs.
Compare our methods directly with one another and label evaluator routing
on the reference row.

**Why is there an unexported distance field?** The v2 format can end a leg
only at a station. If a last drive ends at an intersection, the evaluator
cannot include it. The separate field preserves the simulator's extra
distance. The aggregate table uses evaluator metrics.

### Contributions and extensions

**Which components are external?** The benchmark team provided cases,
generator, baselines and evaluator. The visualizer team provided the map,
playback, JSON import and original results views. Our project connects them
to our own route planning, simulation and dynamic replanning, and adds
browser solving, timed closure controls and fleet comparison.

**Does a larger fleet always use fewer minutes?** The comparison ranks
complete plans by the project objective. An extra van can stay idle and
replay the smaller fleet's best verified solution. A shorter-distance plan
may have a longer makespan.

**Are the Module 3 extensions enabled in the web demo?** The web uses the
standard Greedy, SA and Tabu settings. Whole-job exchange, equal-time
comparison and parallel SA are optional experiments. Quote the worker count,
search budget and seeds when using their results. See the
[Module 3 guide](modules/3_optimization_extensions.md).
