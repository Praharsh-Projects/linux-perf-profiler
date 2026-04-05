# Linux Hardware Performance Profiling Tool

A Linux-based profiling toolkit that captures hardware counter telemetry from `perf`, computes derived CPU/memory efficiency metrics, classifies likely bottlenecks, detects regressions against a baseline, and generates automated markdown + chart reports.

This project is built around the hardware/software boundary: it translates software workload behaviour into PMU-observable execution characteristics.

## Why This Matters

When performance teams debug bottlenecks, they reason with counters: cycles, instructions, cache misses, branch misses, and derived ratios like IPC. This tool automates that loop end-to-end for representative workloads.

## Architecture

```mermaid
flowchart TD
  A["C Workloads"] --> B["run_perf.sh"]
  B --> C["Raw perf outputs (.perf.txt)"]
  C --> D["parse_perf.py"]
  D --> E["Derived metrics (IPC, miss rates)"]
  E --> F["bottleneck.py"]
  E --> G["regression.py"]
  F --> H["report.py"]
  G --> H
  H --> I["Markdown report + charts"]
  I --> J["GitHub Actions artifact + commit"]
```

## Repository Layout

```text
linux-perf-profiler/
├── workloads/
│   ├── matrix_multiply.c
│   ├── memory_bandwidth.c
│   └── branch_stress.c
├── scripts/
│   ├── build_workloads.sh
│   └── run_perf.sh
├── profiler/
│   ├── parse_perf.py
│   ├── bottleneck.py
│   ├── regression.py
│   └── report.py
├── baselines/
│   └── baseline.json
├── reports/
│   └── latest_report.md
├── tests/
│   └── test_parser.py
├── .github/workflows/perf_ci.yml
├── Makefile
├── requirements.txt
└── README.md
```

## Workloads and What They Stress

- `matrix_multiply`: dense arithmetic with high instruction throughput; expected to trend compute-bound.
- `memory_bandwidth`: streaming memory copy loops; expected to expose cache/memory pressure.
- `branch_stress`: branch-heavy random control flow; expected to increase branch miss behaviour.

## Perf Events Collected

`cycles, instructions, cache-misses, cache-references, branch-misses, branches, L1-dcache-loads, L1-dcache-load-misses`

Derived metrics:

- `IPC = instructions / cycles`
- `Cache miss rate = cache-misses / cache-references`
- `Branch miss rate = branch-misses / branches`
- `L1 miss rate = L1-dcache-load-misses / L1-dcache-loads`

## How to Run Locally (3 Commands)

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
PERF_MODE=mock make profile report
```

Then inspect:

- `reports/latest_report.md`
- `reports/figures/ipc.png`
- `reports/figures/cache_miss_rate.png`
- `reports/figures/branch_miss_rate.png`

Notes:

- `PERF_MODE=auto` attempts real `perf stat` first.
- If `perf` is unavailable or permission-restricted, the runner falls back to deterministic mock counters.

## Docker

```bash
docker build -t linux-perf-profiler .
docker run --rm -it -v "$(pwd)":/app linux-perf-profiler bash
```

Inside the container:

```bash
PERF_MODE=mock make profile report
```

## Regression Detector

`profiler/regression.py` compares current metrics to `baselines/baseline.json`.

Default threshold: `10%`.

Regression logic:

- Higher-is-better metric (`ipc`) regresses if it drops more than threshold.
- Lower-is-better metrics (`cache_miss_rate`, `branch_miss_rate`, `l1_miss_rate`, `cycles`) regress if they rise above threshold.

## ARM PMU Note

The event taxonomy here (`cycles`, `instructions`, cache and branch misses) maps directly to PMU concepts used on ARM platforms. Event names can vary across microarchitectures and kernel perf mappings, but the interpretation pipeline (counts → derived ratios → bottleneck hypothesis) is the same methodology used with ARM PMU telemetry.

## CI/CD Automation

GitHub Actions workflow (`.github/workflows/perf_ci.yml`) performs:

1. Build workloads
2. Run pipeline tests
3. Collect perf outputs (mock mode for CI determinism)
4. Generate markdown + plots
5. Commit updated report and upload artifacts

## Example Output

The generated report includes:

- per-workload metric table,
- bottleneck classification summary,
- regression findings against baseline,
- plots for IPC/cache/branch behaviour.

## Tech Stack

- C (characterisation workloads)
- Bash (`perf` orchestration)
- Python (pandas, matplotlib, pytest)
- Linux `perf`
- GitHub Actions
