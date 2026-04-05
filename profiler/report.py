from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from profiler.bottleneck import classify_workloads
from profiler.parse_perf import parse_directory
from profiler.regression import detect_regressions, load_baseline


def _plot_metric(df: pd.DataFrame, metric: str, output_path: Path, title: str) -> None:
    plt.figure(figsize=(8, 4))
    plt.bar(df["workload"], df[metric], color="#2e6bd9")
    plt.title(title)
    plt.ylabel(metric)
    plt.xticks(rotation=20)
    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150)
    plt.close()


def generate_report(
    raw_dir: str | Path = "reports/raw",
    baseline_path: str | Path = "baselines/baseline.json",
    output_md: str | Path = "reports/latest_report.md",
    threshold: float = 0.10,
) -> tuple[pd.DataFrame, list[dict]]:
    metrics = parse_directory(raw_dir)
    if metrics.empty:
        raise ValueError("No perf files found. Run scripts/run_perf.sh first.")

    classified = classify_workloads(metrics)
    baseline = load_baseline(baseline_path)
    regressions = detect_regressions(classified, baseline, threshold=threshold)

    reports_dir = Path(output_md).resolve().parent
    ipc_png = reports_dir / "figures" / "ipc.png"
    cache_png = reports_dir / "figures" / "cache_miss_rate.png"
    branch_png = reports_dir / "figures" / "branch_miss_rate.png"

    _plot_metric(classified, "ipc", ipc_png, "IPC by Workload")
    _plot_metric(classified, "cache_miss_rate", cache_png, "Cache Miss Rate by Workload")
    _plot_metric(classified, "branch_miss_rate", branch_png, "Branch Miss Rate by Workload")

    lines = [
        "# Linux Hardware Performance Profiling Report",
        "",
        "## Workload Metrics",
        classified[
            [
                "workload",
                "ipc",
                "cache_miss_rate",
                "branch_miss_rate",
                "l1_miss_rate",
                "bottleneck",
            ]
        ].to_markdown(index=False),
        "",
        "## Bottleneck Summaries",
    ]

    for _, row in classified.iterrows():
        lines.append(f"- **{row['workload']}**: {row['summary']}")

    lines.extend(["", "## Regression Findings"])
    if regressions:
        reg_df = pd.DataFrame(regressions)
        lines.append(reg_df.to_markdown(index=False))
    else:
        lines.append("No regressions above threshold.")

    lines.extend(
        [
            "",
            "## Charts",
            "- `reports/figures/ipc.png`",
            "- `reports/figures/cache_miss_rate.png`",
            "- `reports/figures/branch_miss_rate.png`",
        ]
    )

    out_path = Path(output_md)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")

    classified.to_csv(reports_dir / "parsed_metrics.csv", index=False)
    return classified, regressions


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate markdown + chart perf report")
    parser.add_argument("--raw-dir", default="reports/raw")
    parser.add_argument("--baseline", default="baselines/baseline.json")
    parser.add_argument("--output", default="reports/latest_report.md")
    parser.add_argument("--threshold", type=float, default=0.10)
    args = parser.parse_args()

    df, regressions = generate_report(
        raw_dir=args.raw_dir,
        baseline_path=args.baseline,
        output_md=args.output,
        threshold=args.threshold,
    )
    print(f"Report generated for {len(df)} workloads")
    print(f"Regressions: {len(regressions)}")


if __name__ == "__main__":
    main()
