#!/usr/bin/env python3
"""Profile the simulation to identify bottlenecks (B-02).

Usage:
    python scripts/profile_simulation.py

This runs a targeted profile on a medium-sized simulation to identify
the top performance bottlenecks.
"""

from __future__ import annotations

import cProfile
import pstats
import sys
from io import StringIO
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from benchmarks.scenarios import BenchmarkScenario, build_scenario_config
from eidolon.config import EidolonConfig
from eidolon.experiments.scenario import build_initial_simulation


def profile_simulation():
    """Run a profiling session on a scaled-down simulation."""
    # Use a smaller scenario for profiling - 500 agents for faster iteration
    scenario = BenchmarkScenario(
        name="profile_128x128_500",
        width=128,
        height=128,
        initial_agent_count=500,
        warmup_ticks=100,
        measured_ticks=200,
        description="Profile scenario: 500 agents on 128x128",
    )
    
    config = build_scenario_config(scenario, EidolonConfig())
    sim = build_initial_simulation(config, seed=42)
    
    # Warmup
    for _ in range(scenario.warmup_ticks):
        sim.step()
    
    # Profile measured phase
    profiler = cProfile.Profile()
    
    for _ in range(scenario.measured_ticks):
        profiler.enable()
        sim.step()
        profiler.disable()
    
    # Get stats
    s = StringIO()
    stats = pstats.Stats(profiler, stream=s)
    stats.sort_stats('cumulative')
    stats.print_stats(30)  # Top 30 functions
    
    return s.getvalue()


def main():
    """Run profiling and print results."""
    print("Profiling simulation...")
    results = profile_simulation()
    print(results)
    
    # Parse and identify top bottlenecks
    print("\n" + "="*60)
    print("TOP BOTTLENECKS IDENTIFIED:")
    print("="*60)
    
    # Key subsystems to look for
    key_methods = [
        'step', 'grow', 'spread', 'update_all_agents', 'update_agent',
        'seek_mate', '_nearest_viable_mate', 'eat', 'wander',
        'move', 'is_occupied', '_dies_this_tick'
    ]
    
    for method in key_methods:
        if method in results:
            print(f"\nFound: {method}")


if __name__ == "__main__":
    main()