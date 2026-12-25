"""Performance regression gate (B-11).

Runs three benchmark cases from benchmarks/baseline.json and fails if any
is more than 20 percent slower than the baseline measurement.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

BASELINE_FILE = (
    Path(__file__).parent.parent.parent / "benchmarks" / "baseline.json"
)

REGRESSION_THRESHOLD = 1.20  # 20% slower triggers failure


def _load_baseline() -> dict:
    with open(BASELINE_FILE) as f:
        return json.load(f)


def _run_benchmark(scenario_name: str) -> dict:
    """Run a single benchmark scenario and return its measurements."""
    result = subprocess.run(
        [
            sys.executable,
            Path(__file__).parent.parent.parent / "benchmarks" / "bench_sim.py",
            "--scenario",
            scenario_name,
            "--no-profile",
        ],
        capture_output=True,
        text=True,
        timeout=120,
        cwd=Path(__file__).parent.parent.parent,
    )
    assert result.returncode == 0, f"Benchmark failed for {scenario_name}: {result.stderr}"
    data = json.loads(result.stdout)
    scenarios = {s["name"]: s for s in data["scenarios"]}
    return scenarios[scenario_name]


@pytest.mark.perf
def test_baseline_56x56_200_not_regressed():
    """Baseline 56x56 with 200 agents must not be more than 20% slower."""
    baseline = _load_baseline()["baseline_56x56_200"]
    expected_tps = baseline["measured_tps"]

    result = _run_benchmark("baseline_56x56_200")
    actual_tps = result["measured_tps"]

    assert actual_tps > 0, f"Measured TPS must be positive, got {actual_tps}"
    slowdown = expected_tps / actual_tps if actual_tps > 0 else float("inf")
    assert slowdown <= REGRESSION_THRESHOLD, (
        f"Performance regression: {actual_tps:.2f} TPS is {slowdown:.2f}x slower "
        f"than baseline {expected_tps:.2f} TPS (limit: {REGRESSION_THRESHOLD:.2f}x)"
    )


@pytest.mark.perf
def test_scale_128x128_1000_not_regressed():
    """128x128 with 1000 agents must not be more than 20% slower than baseline."""
    baseline = _load_baseline()["scale_128x128_1000"]
    expected_tps = baseline.get("measured_tps")
    if expected_tps is None:
        pytest.skip("No baseline measurement for scale_128x128_1000")

    result = _run_benchmark("scale_128x128_1000")
    actual_tps = result["measured_tps"]

    assert actual_tps > 0, f"Measured TPS must be positive, got {actual_tps}"
    slowdown = expected_tps / actual_tps if actual_tps > 0 else float("inf")
    assert slowdown <= REGRESSION_THRESHOLD, (
        f"Performance regression: {actual_tps:.2f} TPS is {slowdown:.2f}x slower "
        f"than baseline {expected_tps:.2f} TPS (limit: {REGRESSION_THRESHOLD:.2f}x)"
    )


@pytest.mark.perf
def test_scale_256x256_5000_not_regressed():
    """256x256 with 5000 agents must not be more than 20% slower than baseline."""
    baseline = _load_baseline()["scale_256x256_5000"]
    expected_tps = baseline.get("measured_tps")
    if expected_tps is None:
        pytest.skip("No baseline measurement for scale_256x256_5000")

    result = _run_benchmark("scale_256x256_5000")
    actual_tps = result["measured_tps"]

    assert actual_tps > 0, f"Measured TPS must be positive, got {actual_tps}"
    slowdown = expected_tps / actual_tps if actual_tps > 0 else float("inf")
    assert slowdown <= REGRESSION_THRESHOLD, (
        f"Performance regression: {actual_tps:.2f} TPS is {slowdown:.2f}x slower "
        f"than baseline {expected_tps:.2f} TPS (limit: {REGRESSION_THRESHOLD:.2f}x)"
    )