# API and visualizer

The supplied benchmark v2 visualizer is served from
`rebalancer/web/static/index.html`. The app uses the Python backend for solving
and evaluation. The frontend shows the replay, route sheets and allocation.

- `GET /api/cases` lists the manifest. `GET /api/cases/{id}` returns its v2 JSON.
- `POST /api/solve` accepts a v2 case, algorithm and seed. It returns an
  explicit solution, evaluator replay and a separate reroute log.
- `POST /api/evaluate` verifies an uploaded solution against a v2 case.
- `POST /api/fleet` compares two through five vans on the same case.

A manual closure reruns the solver with an extra event at the chosen
simulation minute and the same algorithm and seed. The simulator still
learns the closure at the event time. The page pauses at that point
of the updated replay. If an imported solution supplies roads, the evaluator checks
those roads against the added closure.

The HTML can also play imported files directly without the Python server.
