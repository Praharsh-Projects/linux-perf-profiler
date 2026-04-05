from __future__ import annotations

import pandas as pd


def classify_row(row: pd.Series) -> tuple[str, str]:
    ipc = float(row.get("ipc", 0.0))
    cache_miss_rate = float(row.get("cache_miss_rate", 0.0))
    branch_miss_rate = float(row.get("branch_miss_rate", 0.0))
    l1_miss_rate = float(row.get("l1_miss_rate", 0.0))

    if branch_miss_rate >= 0.15 and ipc < 1.25:
        return (
            "branch-bound",
            f"High branch miss rate ({branch_miss_rate:.1%}) with low IPC ({ipc:.2f}) suggests branch predictor pressure.",
        )

    if (cache_miss_rate >= 0.25 or l1_miss_rate >= 0.20) and ipc < 1.25:
        return (
            "memory-bound",
            f"High cache miss behaviour (LLC {cache_miss_rate:.1%}, L1 {l1_miss_rate:.1%}) with low IPC ({ipc:.2f}).",
        )

    if ipc >= 1.6 and cache_miss_rate < 0.10 and branch_miss_rate < 0.05:
        return (
            "compute-bound",
            f"High IPC ({ipc:.2f}) and low miss rates indicate efficient compute throughput.",
        )

    return (
        "mixed",
        f"Metrics are mixed (IPC {ipc:.2f}, cache miss {cache_miss_rate:.1%}, branch miss {branch_miss_rate:.1%}).",
    )


def classify_workloads(df: pd.DataFrame) -> pd.DataFrame:
    data = df.copy()
    labels: list[str] = []
    summaries: list[str] = []

    for _, row in data.iterrows():
        label, summary = classify_row(row)
        labels.append(label)
        summaries.append(summary)

    data["bottleneck"] = labels
    data["summary"] = summaries
    return data
