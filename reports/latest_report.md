# Linux Hardware Performance Profiling Report

## Workload Metrics
| workload         |      ipc |   cache_miss_rate |   branch_miss_rate |   l1_miss_rate | bottleneck    |
|:-----------------|---------:|------------------:|-------------------:|---------------:|:--------------|
| branch_stress    | 1.09524  |          0.138889 |          0.33871   |       0.28     | branch-bound  |
| matrix_multiply  | 2.5      |          0.05     |          0.0166667 |       0.05     | compute-bound |
| memory_bandwidth | 0.846154 |          0.6875   |          0.0454545 |       0.357143 | memory-bound  |

## Bottleneck Summaries
- **branch_stress**: High branch miss rate (33.9%) with low IPC (1.10) suggests branch predictor pressure.
- **matrix_multiply**: High IPC (2.50) and low miss rates indicate efficient compute throughput.
- **memory_bandwidth**: High cache miss behaviour (LLC 68.8%, L1 35.7%) with low IPC (0.85).

## Regression Findings
No regressions above threshold.

## Charts
- `reports/figures/ipc.png`
- `reports/figures/cache_miss_rate.png`
- `reports/figures/branch_miss_rate.png`