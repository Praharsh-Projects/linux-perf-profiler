from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


HIGHER_IS_BETTER = {"ipc"}
LOWER_IS_BETTER = {"cache_miss_rate", "branch_miss_rate", "l1_miss_rate", "cycles"}


def load_baseline(path: str | Path) -> dict:
    baseline_path = Path(path)
    if not baseline_path.exists():
        return {"workloads": {}}
    return json.loads(baseline_path.read_text(encoding="utf-8"))


def save_baseline(df: pd.DataFrame, path: str | Path) -> None:
    workloads = {}
    for _, row in df.iterrows():
        workloads[str(row["workload"])] = {
            "ipc": float(row.get("ipc", 0.0)),
            "cache_miss_rate": float(row.get("cache_miss_rate", 0.0)),
            "branch_miss_rate": float(row.get("branch_miss_rate", 0.0)),
            "l1_miss_rate": float(row.get("l1_miss_rate", 0.0)),
            "cycles": float(row.get("cycles", 0.0)),
        }

    payload = {"workloads": workloads}
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def detect_regressions(current_df: pd.DataFrame, baseline: dict, threshold: float = 0.10) -> list[dict]:
    findings: list[dict] = []
    baseline_workloads = baseline.get("workloads", {})

    for _, row in current_df.iterrows():
        workload = str(row["workload"])
        base_metrics = baseline_workloads.get(workload)
        if not base_metrics:
            continue

        for metric, base_value in base_metrics.items():
            current_value = float(row.get(metric, 0.0))
            if base_value == 0:
                continue

            delta = (current_value - base_value) / base_value
            regressed = False

            if metric in HIGHER_IS_BETTER and delta < -threshold:
                regressed = True
            if metric in LOWER_IS_BETTER and delta > threshold:
                regressed = True

            if regressed:
                findings.append(
                    {
                        "workload": workload,
                        "metric": metric,
                        "baseline": base_value,
                        "current": current_value,
                        "delta_pct": delta * 100.0,
                    }
                )

    return findings
