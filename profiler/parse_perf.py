from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import pandas as pd

EVENTS = [
    "cycles",
    "instructions",
    "cache-misses",
    "cache-references",
    "branch-misses",
    "branches",
    "L1-dcache-loads",
    "L1-dcache-load-misses",
]


def _parse_numeric(token: str) -> float | None:
    cleaned = token.strip().replace(",", "")
    if not cleaned or "not" in cleaned.lower() or "<" in cleaned:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def parse_perf_file(path: str | Path) -> dict[str, float]:
    file_path = Path(path)
    counts: dict[str, float] = {event: 0.0 for event in EVENTS}

    for raw_line in file_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line:
            continue

        for event in EVENTS:
            if event not in line:
                continue

            prefix = line.split(event)[0]
            numbers = re.findall(r"[-+]?\d[\d,]*\.?\d*", prefix)
            if not numbers and "," in line:
                first_col = line.split(",")[0]
                numbers = [first_col]

            if numbers:
                value = _parse_numeric(numbers[-1])
                if value is not None:
                    counts[event] = value
            break

    return counts


def derive_metrics(counts: dict[str, float]) -> dict[str, float]:
    cycles = counts.get("cycles", 0.0)
    instructions = counts.get("instructions", 0.0)
    cache_misses = counts.get("cache-misses", 0.0)
    cache_refs = counts.get("cache-references", 0.0)
    branch_misses = counts.get("branch-misses", 0.0)
    branches = counts.get("branches", 0.0)
    l1_loads = counts.get("L1-dcache-loads", 0.0)
    l1_load_misses = counts.get("L1-dcache-load-misses", 0.0)

    ipc = instructions / cycles if cycles > 0 else 0.0
    cache_miss_rate = cache_misses / cache_refs if cache_refs > 0 else 0.0
    branch_miss_rate = branch_misses / branches if branches > 0 else 0.0
    l1_miss_rate = l1_load_misses / l1_loads if l1_loads > 0 else 0.0

    return {
        "ipc": ipc,
        "cache_miss_rate": cache_miss_rate,
        "branch_miss_rate": branch_miss_rate,
        "l1_miss_rate": l1_miss_rate,
    }


def parse_directory(input_dir: str | Path) -> pd.DataFrame:
    root = Path(input_dir)
    rows: list[dict[str, float | str]] = []

    for file_path in sorted(root.glob("*.perf.txt")):
        counts = parse_perf_file(file_path)
        metrics = derive_metrics(counts)
        workload = file_path.name.replace(".perf.txt", "")

        row: dict[str, float | str] = {"workload": workload}
        row.update(counts)
        row.update(metrics)
        rows.append(row)

    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse perf stat outputs and derive metrics")
    parser.add_argument("--input-dir", default="reports/raw")
    parser.add_argument("--output-csv", default="reports/parsed_metrics.csv")
    parser.add_argument("--output-json", default="reports/parsed_metrics.json")
    args = parser.parse_args()

    df = parse_directory(args.input_dir)
    output_csv = Path(args.output_csv)
    output_json = Path(args.output_json)
    output_csv.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(output_csv, index=False)
    output_json.write_text(df.to_json(orient="records", indent=2), encoding="utf-8")

    print(f"Parsed {len(df)} workloads")
    print(f"CSV: {output_csv}")
    print(f"JSON: {output_json}")


if __name__ == "__main__":
    main()
