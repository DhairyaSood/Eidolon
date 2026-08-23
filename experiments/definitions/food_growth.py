"""Controlled food-growth experiment.

Both runs start from the same initial checkpoint and differ only
in the runtime food-growth multiplier.
"""

from eidolon.config import CONFIG
from eidolon.experiments import (
    ConfigOverride,
    ExperimentSpec,
    InitializationMode,
    RunSpec,
    Scenario,
)


SCENARIO = Scenario.from_config(
    identifier="food-growth-scenario",
    config=CONFIG,
    seed=1234,
)


EXPERIMENT = ExperimentSpec(
    identifier="food-growth",
    name="Food Growth Comparison",
    description=(
        "Compare normal food growth against accelerated "
        "food growth from the same initial simulation state."
    ),
    scenario=SCENARIO,
    runs=(
        RunSpec(
            identifier="baseline",
            label="Baseline",
        ),
        RunSpec(
            identifier="high-food",
            label="High Food",
            runtime_overrides=(
                ConfigOverride(
                    path=(
                        "vegetation."
                        "global_food_growth_multiplier"
                    ),
                    value=2.0,
                ),
            ),
        ),
    ),
    duration_ticks=5000,
    sample_interval=100,
    metric_ids=(
        "population.alive",
        "world.total_food",
        "agent.average_energy",
        "agent.average_hunger",
    ),
    initialization_mode=(
        InitializationMode.SHARED_CHECKPOINT
    ),
)