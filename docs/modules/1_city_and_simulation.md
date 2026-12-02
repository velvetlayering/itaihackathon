# City graph and simulation

`rebalancer/benchmarks/adapters/v2.py` maps v2 nodes, stations, directed roads
and events to the shared model. `rebalancer/city/pathfinding.py` runs A* on a
snapshot of open roads using the selected period's weights. A path can differ
between opposite directions.

`rebalancer/simulation/engine.py` advances the vans to each road event.
A van already on a closed edge finishes that edge. Newly scheduled travel
avoids it. The engine saves visited stops and the edges driven between them.

`tests/test_city.py` compares A* against Floyd–Warshall on the directed graph.
`tests/test_simulation.py` covers simultaneous timing, closures and conservation
of scooter stock.
