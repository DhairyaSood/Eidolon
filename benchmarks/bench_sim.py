#!/usr/bin/env python3
"""Benchmark harness for simulation scaling tests (B-01).

Usage:
    python benchmarks/bench_sim.py

Outputs:
    - prints JSON results to stdout
    - prints markdown table to stderr (for logging)
"""

from __future__ import annotations

import json
import sys
import time
import tracemalloc
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import TYPE_CHECKING

# Add the project root to the path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from benchmarks.scenarios import SCALING_SCENARIOS, BenchmarkScenario, build_scenario_config
from eidolon.config import EidolonConfig

if TYPE_CHECKING:
    from eidolon.core.simulation import Simulation


@dataclass
class SubsecondTiming:
    """Timing breakdown for a single tick."""
    grow: float  # milliseconds
    spread: float  # milliseconds
    agent_update: float  # milliseconds
    reproduction: float  # milliseconds
    total: float  # milliseconds


@dataclass
class BenchmarkResult:
    """Results from benchmarking a single scenario."""
    name: str
    description: str
    initial_agent_count: int | None
    final_agent_count: int
    warmup_ticks: int
    measured_ticks: int
    warmup_tps: float
    measured_tps: float
    ms_per_tick_warmup: float
    ms_per_tick_measured: float
    peak_memory_mb: float
    tick_timing: SubsecondTiming | None
    world_width: int
    world_height: int

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        result = asdict(self)
        if self.tick_timing:
            result['tick_timing'] = asdict(self.tick_timing)
        else:
            result['tick_timing'] = None
        return result


def run_benchmark(
    scenario: BenchmarkScenario,
    profile_subsystem_timing: bool = True,
) -> BenchmarkResult:
    """Run a single benchmark scenario and return results."""
    from eidolon.experiments.scenario import build_initial_simulation

    config = build_scenario_config(scenario, EidolonConfig())

    # Build initial simulation
    sim = build_initial_simulation(config, seed=scenario.name.__hash__() & 0xFFFFFFFF)

    initial_agent_count = len([a for a in sim.agents if a.alive])

    # Warmup phase - track warmup time
    warmup_start = time.perf_counter()
    for _ in range(scenario.warmup_ticks):
        sim.step()
    warmup_elapsed = time.perf_counter() - warmup_start

    # Start memory tracking for measurement phase
    tracemalloc.start()
    tracemalloc.reset_peak()

    # Measurement phase - with optional subsystem timing
    if profile_subsystem_timing:
        tick_timings: list[SubsecondTiming] = []

        for _ in range(scenario.measured_ticks):
            t0 = time.perf_counter_ns()

            # Food system grow
            t_grow_start = time.perf_counter_ns()
            sim.food_system.grow(sim.world, delta_time=1.0)
            t_grow_end = time.perf_counter_ns()

            # Food system spread
            t_spread_start = time.perf_counter_ns()
            sim.food_system.spread(sim.world)
            t_spread_end = time.perf_counter_ns()

            # Agent update
            t_agent_start = time.perf_counter_ns()
            sim.update_all_agents()
            t_agent_end = time.perf_counter_ns()

            # Reproduction
            t_repro_start = time.perf_counter_ns()
            sim.run_reproduction_pass()
            t_repro_end = time.perf_counter_ns()

            sim.clock.advance()

            t_total = time.perf_counter_ns() - t0
            tick_timings.append(SubsecondTiming(
                grow=(t_grow_end - t_grow_start) / 1_000_000,
                spread=(t_spread_end - t_spread_start) / 1_000_000,
                agent_update=(t_agent_end - t_agent_start) / 1_000_000,
                reproduction=(t_repro_end - t_repro_start) / 1_000_000,
                total=t_total / 1_000_000,
            ))

        # Total time is sum of all tick times (in milliseconds, convert to seconds)
        measured_elapsed = sum(t.total for t in tick_timings) / 1000.0

        # Compute average timing from last N ticks (skip warmup artifacts)
        sample_timings = tick_timings[-min(100, len(tick_timings)):]
        avg_timing = SubsecondTiming(
            grow=sum(t.grow for t in sample_timings) / len(sample_timings),
            spread=sum(t.spread for t in sample_timings) / len(sample_timings),
            agent_update=sum(t.agent_update for t in sample_timings) / len(sample_timings),
            reproduction=sum(t.reproduction for t in sample_timings) / len(sample_timings),
            total=sum(t.total for t in sample_timings) / len(sample_timings),
        )
    else:
        start_time = time.perf_counter()
        for _ in range(scenario.measured_ticks):
            sim.step()
        measured_elapsed = time.perf_counter() - start_time
        avg_timing = None

    # Get peak memory
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    peak_memory_mb = peak / (1024 * 1024)

    final_agent_count = len([a for a in sim.agents if a.alive])

    measured_tps = scenario.measured_ticks / measured_elapsed if measured_elapsed > 0 else 0.0
    warmup_tps = scenario.warmup_ticks / warmup_elapsed if warmup_elapsed > 0 else 0.0

    return BenchmarkResult(
        name=scenario.name,
        description=scenario.description,
        initial_agent_count=initial_agent_count,
        final_agent_count=final_agent_count,
        warmup_ticks=scenario.warmup_ticks,
        measured_ticks=scenario.measured_ticks,
        warmup_tps=warmup_tps,
        measured_tps=measured_tps,
        ms_per_tick_warmup=warmup_elapsed * 1000 / scenario.warmup_ticks if scenario.warmup_ticks > 0 else 0.0,
        ms_per_tick_measured=measured_elapsed * 1000 / scenario.measured_ticks if scenario.measured_ticks > 0 else 0.0,
        peak_memory_mb=peak_memory_mb,
        tick_timing=avg_timing,
        world_width=scenario.width,
        world_height=scenario.height,
    )


def print_markdown_table(results: list[BenchmarkResult]) -> str:
    """Generate a markdown table from benchmark results."""
    lines = [
        "\n# Simulation Benchmark Results\n",
        "\n## Performance Summary\n",
        "",
        "| Scenario | World Size | Agents | Warmup TPS | Measured TPS | Ms/Tick | Peak Memory |",
        "|----------|------------|--------|------------|--------------|---------|-------------|",
    ]

    for r in results:
        lines.append(
            f"| {r.name} | {r.world_width}x{r.world_height} | {r.initial_agent_count} -> {r.final_agent_count} | "
            f"{r.warmup_tps:.1f} | {r.measured_tps:.1f} | {r.ms_per_tick_measured:.3f} | {r.peak_memory_mb:.1f}MB |"
        )

    lines.extend([
        "",
        "## Subsystem Timing Breakdown\n",
        "",
        "| Scenario | Grow ms | Spread ms | Agent Update ms | Repro ms | Total ms |",
        "|----------|---------|-----------|-----------------|----------|----------|",
    ])

    for r in results:
        if r.tick_timing:
            lines.append(
                f"| {r.name} | {r.tick_timing.grow:.3f} | {r.tick_timing.spread:.3f} | "
                f"{r.tick_timing.agent_update:.3f} | {r.tick_timing.reproduction:.3f} | {r.tick_timing.total:.3f} |"
            )
        else:
            lines.append(f"| {r.name} | N/A | N/A | N/A | N/A | N/A |")

    return "\n".join(lines)


def main() -> int:
    """Run all benchmark scenarios and output results."""
    import argparse

    parser = argparse.ArgumentParser(description="Run simulation benchmarks")
    parser.add_argument(
        "--scenario",
        type=str,
        help="Run a specific scenario by name",
    )
    parser.add_argument(
        "--no-profile",
        action="store_true",
        help="Disable subsystem timing",
    )
    args = parser.parse_args()

    results: list[BenchmarkResult] = []

    # Start memory tracking
    tracemalloc.start()

    scenarios_to_run = SCALING_SCENARIOS
    if args.scenario:
        from benchmarks.scenarios import get_scenario_by_name
        s = get_scenario_by_name(args.scenario)
        if s is None:
            print(f"Unknown scenario: {args.scenario}", file=sys.stderr)
            return 1
        scenarios_to_run = [s]

    for scenario in scenarios_to_run:
        print(f"Running {scenario.name}...", file=sys.stderr)
        result = run_benchmark(scenario, profile_subsystem_timing=not args.no_profile)
        results.append(result)
        print(f"  {result.measured_tps:.1f} TPS, {result.ms_per_tick_measured:.3f}ms/tick", file=sys.stderr)

    # Output JSON to stdout
    output = {
        "benchmark": "simulation_scaling",
        "scenarios": [r.to_dict() for r in results],
    }
    print(json.dumps(output, indent=2))

    # Print markdown table to stderr for logging
    print(print_markdown_table(results), file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.exit(main())