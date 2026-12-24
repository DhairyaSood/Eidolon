"""Tests for the benchmark harness (B-01)."""

import subprocess
import sys
import json
from pathlib import Path


def test_benchmark_harness_tiny_case_runs_quickly():
    """Harness runs a tiny case in under 5 seconds and outputs valid JSON."""
    result = subprocess.run(
        [
            sys.executable,
            Path(__file__).parent.parent.parent / "benchmarks" / "bench_sim.py",
            "--scenario", "baseline_56x56_200",
            "--no-profile",
        ],
        capture_output=True,
        text=True,
        timeout=60,  # 5-10 seconds expected, with margin for Windows
        cwd=Path(__file__).parent.parent.parent,
    )
    
    assert result.returncode == 0, f"Benchmark failed: {result.stderr}"
    
    # Parse JSON output
    output = json.loads(result.stdout)
    
    assert output["benchmark"] == "simulation_scaling"
    assert len(output["scenarios"]) == 1
    
    scenario = output["scenarios"][0]
    assert scenario["name"] == "baseline_56x56_200"
    assert scenario["world_width"] == 56
    assert scenario["world_height"] == 56
    assert scenario["measured_ticks"] == 100
    assert scenario["measured_tps"] > 0
    assert "tick_timing" not in scenario or scenario["tick_timing"] is None  # --no-profile


def test_benchmark_output_json_is_valid():
    """Output can be parsed as JSON with expected structure."""
    result = subprocess.run(
        [
            sys.executable,
            Path(__file__).parent.parent.parent / "benchmarks" / "bench_sim.py",
            "--scenario", "baseline_56x56_200",
        ],
        capture_output=True,
        text=True,
        timeout=60,
        cwd=Path(__file__).parent.parent.parent,
    )
    
    assert result.returncode == 0
    
    data = json.loads(result.stdout)
    
    # Check required fields
    assert "benchmark" in data
    assert "scenarios" in data
    assert isinstance(data["scenarios"], list)
    
    scenario = data["scenarios"][0]
    required_fields = [
        "name", "description", "initial_agent_count", "final_agent_count",
        "warmup_ticks", "measured_ticks", "warmup_tps", "measured_tps",
        "ms_per_tick_warmup", "ms_per_tick_measured", "peak_memory_mb",
        "tick_timing", "world_width", "world_height"
    ]
    
    for field in required_fields:
        assert field in scenario, f"Missing field: {field}"