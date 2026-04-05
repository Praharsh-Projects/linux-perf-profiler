from pathlib import Path

from profiler.parse_perf import derive_metrics, parse_perf_file


def test_parse_perf_file_fixture() -> None:
    fixture = Path(__file__).parent / "fixtures" / "matrix_multiply.perf.txt"
    counts = parse_perf_file(fixture)

    assert counts["cycles"] == 1_000_000_000
    assert counts["instructions"] == 2_500_000_000
    assert counts["cache-misses"] == 8_000_000


def test_derive_metrics() -> None:
    metrics = derive_metrics(
        {
            "cycles": 1_000_000_000,
            "instructions": 2_500_000_000,
            "cache-misses": 8_000_000,
            "cache-references": 160_000_000,
            "branch-misses": 2_000_000,
            "branches": 120_000_000,
            "L1-dcache-loads": 200_000_000,
            "L1-dcache-load-misses": 10_000_000,
        }
    )

    assert round(metrics["ipc"], 2) == 2.50
    assert round(metrics["cache_miss_rate"], 2) == 0.05
    assert round(metrics["branch_miss_rate"], 4) == 0.0167
