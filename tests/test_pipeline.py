import subprocess
from pathlib import Path


def test_full_pipeline_generates_report() -> None:
    root = Path(__file__).resolve().parents[1]

    subprocess.run([str(root / "scripts" / "build_workloads.sh")], check=True)
    env = dict(**__import__("os").environ)
    env["PERF_MODE"] = "mock"
    env["PERF_WORKLOADS"] = "matrix_multiply"
    subprocess.run([str(root / "scripts" / "run_perf.sh")], check=True, env=env)

    subprocess.run(
        [
            "python",
            "-m",
            "profiler.report",
            "--raw-dir",
            str(root / "reports" / "raw"),
            "--baseline",
            str(root / "baselines" / "baseline.json"),
            "--output",
            str(root / "reports" / "latest_report.md"),
        ],
        check=True,
        cwd=root,
    )

    report = root / "reports" / "latest_report.md"
    assert report.exists()
    text = report.read_text(encoding="utf-8")
    assert "matrix_multiply" in text
