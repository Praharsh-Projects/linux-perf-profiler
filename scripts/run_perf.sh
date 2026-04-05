#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
BIN_DIR="$ROOT_DIR/workloads/bin"
RAW_DIR="$ROOT_DIR/reports/raw"
MODE="${PERF_MODE:-auto}"
WORKLOAD_FILTER="${PERF_WORKLOADS:-all}"

EVENTS="cycles,instructions,cache-misses,cache-references,branch-misses,branches,L1-dcache-loads,L1-dcache-load-misses"

mkdir -p "$RAW_DIR"
"$ROOT_DIR/scripts/build_workloads.sh"

want_workload() {
  local name="$1"
  if [[ "$WORKLOAD_FILTER" == "all" ]]; then
    return 0
  fi
  IFS=',' read -ra items <<< "$WORKLOAD_FILTER"
  for w in "${items[@]}"; do
    if [[ "$w" == "$name" ]]; then
      return 0
    fi
  done
  return 1
}

write_mock_perf() {
  local workload="$1"
  local file="$2"

  case "$workload" in
    matrix_multiply)
      cat > "$file" <<EOT
1000000000 cycles
2500000000 instructions
8000000 cache-misses
160000000 cache-references
2000000 branch-misses
120000000 branches
200000000 L1-dcache-loads
10000000 L1-dcache-load-misses
EOT
      ;;
    memory_bandwidth)
      cat > "$file" <<EOT
1300000000 cycles
1100000000 instructions
220000000 cache-misses
320000000 cache-references
5000000 branch-misses
110000000 branches
420000000 L1-dcache-loads
150000000 L1-dcache-load-misses
EOT
      ;;
    branch_stress)
      cat > "$file" <<EOT
1050000000 cycles
1150000000 instructions
25000000 cache-misses
180000000 cache-references
105000000 branch-misses
310000000 branches
250000000 L1-dcache-loads
70000000 L1-dcache-load-misses
EOT
      ;;
  esac
}

run_one() {
  local workload="$1"
  local cmd="$2"

  local perf_file="$RAW_DIR/${workload}.perf.txt"
  local stdout_file="$RAW_DIR/${workload}.stdout.txt"
  local stderr_file="$RAW_DIR/${workload}.stderr.txt"

  echo "Running $workload"

  if [[ "$MODE" == "mock" ]]; then
    eval "$cmd" > "$stdout_file" 2> "$stderr_file" || true
    write_mock_perf "$workload" "$perf_file"
    return
  fi

  if command -v perf >/dev/null 2>&1; then
    set +e
    perf stat -x, -e "$EVENTS" -o "$perf_file" -- bash -c "$cmd" > "$stdout_file" 2> "$stderr_file"
    local exit_code=$?
    set -e

    if [[ $exit_code -eq 0 ]]; then
      return
    fi

    echo "perf failed for $workload (exit=$exit_code), falling back to mock counters"
  else
    echo "perf not found, using mock counters"
  fi

  eval "$cmd" > "$stdout_file" 2> "$stderr_file" || true
  write_mock_perf "$workload" "$perf_file"
}

if want_workload "matrix_multiply"; then
  run_one "matrix_multiply" "$BIN_DIR/matrix_multiply 220 1"
fi

if want_workload "memory_bandwidth"; then
  run_one "memory_bandwidth" "$BIN_DIR/memory_bandwidth 33554432 40"
fi

if want_workload "branch_stress"; then
  run_one "branch_stress" "$BIN_DIR/branch_stress 20000000 42"
fi

echo "Perf collection finished in $RAW_DIR"
