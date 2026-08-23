"""Independent-world replication experiment.

All runs use the same simulation configuration and rules,
but intentionally receive different initial seeds.
"""

from eidolon.config import CONFIG
from eidolon.experiments import (
    ExperimentSpec,
    InitializationMode,
    RunSpec,
    Scenario,
)


SCENARIO = Scenario.from_config(
    identifier="replication-scenario",
    config=CONFIG,
    seed=1234,
)


EXPERIMENT = ExperimentSpec(
    identifier="independent-replication",
    name="Independent World Replications",
    description=(
        "Run identical simulation conditions from different "
        "initial random seeds to measure stochastic variation."
    ),
    scenario=SCENARIO,
    runs=(
        RunSpec(
            identifier="seed-1001",
            label="Seed 1001",
            seed=1001,
        ),
        RunSpec(
            identifier="seed-1002",
            label="Seed 1002",
            seed=1002,
        ),
        RunSpec(
            identifier="seed-1003",
            label="Seed 1003",
            seed=1003,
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
        InitializationMode.INDEPENDENT_INITIALIZATION
    ),
)