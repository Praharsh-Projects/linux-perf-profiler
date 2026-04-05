#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
BIN_DIR="$ROOT_DIR/workloads/bin"
mkdir -p "$BIN_DIR"

CFLAGS="-O2 -std=c11 -D_POSIX_C_SOURCE=200809L -Wall -Wextra"

cc $CFLAGS "$ROOT_DIR/workloads/matrix_multiply.c" -o "$BIN_DIR/matrix_multiply"
cc $CFLAGS "$ROOT_DIR/workloads/memory_bandwidth.c" -o "$BIN_DIR/memory_bandwidth"
cc $CFLAGS "$ROOT_DIR/workloads/branch_stress.c" -o "$BIN_DIR/branch_stress"

echo "Built workloads in $BIN_DIR"
