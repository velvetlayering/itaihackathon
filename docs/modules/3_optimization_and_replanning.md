# Optimization and replanning

The solvers share neighbourhood moves for assignments and route order.
Simulated Annealing accepts some worse moves while it cools. Tabu Search
samples candidates, marks recently changed jobs as tabu, and uses aspiration
when a move improves the best known result. Both keep the best plan found.

When a closure affects a remaining path, dynamic replanning has two stages.

1. Rebuild paths on the new road graph and repair invalid stops.
2. Try to improve the remaining assignment and stop order. Apply the new
   plan if it improves the objective.

A van already driving reaches the next node before following the new plan.
Its load is tied to that van. Already idle vans stay idle so the v2 replay,
which has no wait action, reproduces the schedule. The reroute log records
when and where a path changed and which remaining edges replaced it.

## Optional search settings

Independent SA restarts can run in separate processes. Whole-job exchange is an
optional neighbour shared by SA and Tabu. The comparison command gives each
algorithm the same search time and validates the results with benchmark v2.
Default solver calls keep the upstream settings and random move sequence.
See [extension commands and limits](3_optimization_extensions.md).
