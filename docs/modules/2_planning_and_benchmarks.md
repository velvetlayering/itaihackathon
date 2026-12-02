# Planning and benchmarks

`rebalancer/planning/` converts station differences to pickup and delivery jobs.
A route must pick up a job before delivering it, use legal paths, stay within
capacity and meet the deadline. The planner prioritizes fewer missing scooters,
then lower distance and shorter makespan.

`rebalancer/benchmarks/runner.py` plans, simulates and checks the result with
the v2 evaluator. The report uses replayed station visits and travel times.
The planned path can diverge from the driven path when a closure arrives.
See the [benchmark format](../benchmark_format.md) for replay semantics.

`plan` exports one case. `benchmark` compares methods over selected cases and
seeds. `suite` runs the corpus. `fleet` varies vans on a benchmark v2 case.

- [Как работают планирование и бенчмарки](../planning_benchmark_workflow.md)
- [Ревью планировщика и бенчмарков](../planning_benchmark_review.md)
