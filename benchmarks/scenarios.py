"""Benchmark scenarios for simulation scaling tests (B-01).

Each scenario defines world size, initial agent count, and other parameters
for reproducible performance measurement.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from eidolon.config import EidolonConfig

if TYPE_CHECKING:
    from eidolon.core.simulation import Simulation


@dataclass(frozen=True)
class BenchmarkScenario:
    """A test scenario with specific world size and agent count.

    Attributes:
        name: Human-readable scenario name
        width: World width in tiles
        height: World height in tiles
        initial_agent_count: Exact number of agents to spawn
        warmup_ticks: Number of warm-up ticks before measurement
        measured_ticks: Number of ticks to measure
        description: Brief description of the scenario
    """

    name: str
    width: int
    height: int
    initial_agent_count: int | None = None
    warmup_ticks: int = 300
    measured_ticks: int = 500
    description: str = ""

    @property
    def total_ticks(self) -> int:
        return self.warmup_ticks + self.measured_ticks

    @property
    def agent_density(self) -> float:
        """Agents per square tile."""
        area = self.width * self.height
        if self.initial_agent_count is None or area == 0:
            return 0.0
        return self.initial_agent_count / area


# Standard scaling scenarios for B-01
# Grid of cases: (N, W by H) in {(200, 56), (1000, 128), (5000, 256), (10000, 384)}
SCALING_SCENARIOS = [
    BenchmarkScenario(
        name="baseline_56x56_200",
        width=56,
        height=56,
        initial_agent_count=200,
        warmup_ticks=50,
        measured_ticks=100,
        description="Baseline: 200 agents on 56x56 world (baseline for comparison)",
    ),
    BenchmarkScenario(
        name="scale_128x128_1000",
        width=128,
        height=128,
        initial_agent_count=1000,
        warmup_ticks=300,
        measured_ticks=500,
        description="Target: 1000 agents on 128x128 at 100 ticks/sec or better",
    ),
    BenchmarkScenario(
        name="scale_256x256_5000",
        width=256,
        height=256,
        initial_agent_count=5000,
        warmup_ticks=300,
        measured_ticks=500,
        description="Mid target: 5000 agents on 256x256 at 30 ticks/sec or better",
    ),
    BenchmarkScenario(
        name="scale_384x384_10000",
        width=384,
        height=384,
        initial_agent_count=10000,
        warmup_ticks=200,
        measured_ticks=300,
        description="Stretch target: 10000 agents on 384x384 at 10 ticks/sec or better",
    ),
]


def get_scenario_by_name(name: str) -> BenchmarkScenario | None:
    """Get a scenario by name from the registry."""
    for scenario in SCALING_SCENARIOS:
        if scenario.name == name:
            return scenario
    return None


def build_scenario_config(scenario: BenchmarkScenario, base_config: EidolonConfig) -> EidolonConfig:
    """Build a config for the given scenario.

    Creates a copy of base_config with world dimensions set.
    If initial_agent_count is set, it will be used instead of spawn probability.
    """
    from dataclasses import replace

    config = replace(base_config)
    config.world.width = scenario.width
    config.world.height = scenario.height

    if scenario.initial_agent_count is not None:
        config.population.initial_agent_count = scenario.initial_agent_count

    return config


# Export the scenarios for discovery
__all__ = ["BenchmarkScenario", "SCALING_SCENARIOS", "get_scenario_by_name", "build_scenario_config"]