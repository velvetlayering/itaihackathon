# Module 4: API and interface

**Folder:** `rebalancer/web/`
**Tests:** `tests/test_web.py`
**Course topics:** week 3 (PEAS, types of agents, properties of environments)

## What it does

| File | Purpose |
| --- | --- |
| `api.py` | FastAPI endpoints, simulations in memory |
| `serialize.py` | Python objects to JSON |
| `static/index.html`, `static/styles.css` | Page structure and design |
| `static/js/main.js` | Start and switching of the four views |
| `static/js/live.js` | Plan, playback, closures and replanning |
| `static/js/map.js` | SVG map |
| `static/js/timeline.js` | Load of each van over time |
| `static/js/experiments.js` | Benchmark, fleet and full-day views |
| `static/js/ui.js` | Tables, charts, announcements and long runs |
| `static/js/api.js`, `static/js/palette.js` | Requests with clear errors; van colours |

## Endpoints

| Request | Purpose |
| --- | --- |
| `GET /api/scenarios` | Ids and groups of all scenarios |
| `GET /api/scenarios/{id}` | Details of one scenario |
| `GET /api/city?scenario_id=...` | Map of a scenario |
| `POST /api/simulations` | Build a plan and start a simulation |
| `POST /api/simulations/{id}/advance` | Move the simulation forward |
| `POST /api/simulations/{id}/roads/{road}` | Close or reopen a road (stage 1) |
| `POST /api/simulations/{id}/reoptimise` | Full replan (stage 2) |
| `POST /api/simulations/{id}/reset` | Return to the first plan |
| `POST /api/benchmark` | Compare the methods on one case |
| `GET /api/benchmark/summary` | Saved results of all cases |
| `POST /api/fleet` | Compare 2-5 vans |
| `POST /api/day` | Simulate a full day in Miami |

FastAPI also creates an interactive description at `/docs`. That page loads files from the
internet. The application itself works offline.

## What you must be able to explain

1. **Where the logic is.** Python plans and simulates. The browser only sends actions and shows the
   returned state, so the rules exist in one place.
2. **Two-stage replanning on screen.** The close request returns the detour immediately. The page
   shows it for at least 0.7 s, so that people can see it, and then requests the full replan. The
   pause is only visual and is not part of the measured times in the event log.
3. **Order of requests.** Requests of one simulation run one after another. Every new plan or reset
   gets a new number, and answers with an old number are ignored.
4. **Long calculations.** Normal `def` endpoints run in worker threads, so the server can still answer
   other requests. Each simulation has a lock.
5. **PEAS of the dispatcher.**
   - *Performance:* missing and uncollected scooters, distance, time, limits that must be kept
   - *Environment:* city, zones, vans, traffic and closures
   - *Actuators:* instructions for the vans: route, pickup, drop-off, collection
   - *Sensors:* van positions and loads, numbers of scooters, road events
6. **Type of agent.** Our dispatcher is a utility-based agent: it compares plans by cost. The
   environment is sequential and dynamic, and to the planner future road events are unknown. The
   current state is fully known. One program controls all vans, so we model one agent, not
   several independent ones.
7. **Accessibility.** Everything works with a keyboard, the map has a text version in tables, colour
   is never the only sign, and the page respects the reduced-motion setting. It was checked by a code
   review and in headless Chrome. It was **not** tested with a screen reader.

## Good to know

- Simulations are stored in memory. After a server restart, build the plan again.
- The server listens only on `127.0.0.1`, so other computers cannot open it.
- It has no accounts or access control and is made only for a local demo.

## Ideas for further work

- [ ] Download of a plan in the shared solution format
- [ ] Import of a scenario file in the browser
- [ ] Two algorithms next to each other on the map
- [ ] Tests with VoiceOver or NVDA and with forced colours
- [ ] Automatic browser tests

Run `python -m pytest tests/test_web.py` after every change, then check the page in a browser.
