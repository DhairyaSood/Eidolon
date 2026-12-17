from eidolon.config import CONFIG
from eidolon.experiments import (
    ConfigOverride,
    ExperimentSpec,
    InitializationMode,
    RunSpec,
    Scenario,
)


METRIC_IDS = (
    "population.initial",
    "population.alive",
    "population.births",
    "population.reproduction_attempts",
    "population.successful_matings",
    "population.mutation_events",
    "population.reproduction_rate",
    "population.female_alive",
    "population.male_alive",
    "agent.average_generation",
    "agent.average_metabolic_rate",
    "agent.average_vision_radius",
    "agent.average_feeding_efficiency",
    "agent.metabolic_rate_variance",
    "agent.vision_radius_variance",
    "agent.feeding_efficiency_variance",
    "world.total_food",
)


def scenario(identifier: str) -> Scenario:
    return Scenario.from_config(
        identifier=identifier,
        config=CONFIG,
        seed=1234,
    )


NO_REPRODUCTION_CONTROL = ExperimentSpec(
    identifier="no-reproduction-control",
    name="No-Reproduction Control",
    description="Confirm that reproduction can be disabled without other lifecycle changes.",
    scenario=scenario("no-reproduction-control-scenario"),
    runs=(RunSpec(
        identifier="maturity-disabled",
        label="Maturity Disabled",
        runtime_overrides=(ConfigOverride(
            "reproduction.maturity_age",
            100000,
        ),),
    ),),
    duration_ticks=500,
    sample_interval=25,
    metric_ids=METRIC_IDS,
)

BASELINE_LIFECYCLE = ExperimentSpec(
    identifier="baseline-lifecycle",
    name="Baseline Sexual Lifecycle",
    description="Observe baseline births, deaths, populations, and trait trajectories.",
    scenario=scenario("baseline-lifecycle-scenario"),
    runs=tuple(
        RunSpec(
            identifier=f"seed-{seed}",
            label=f"Seed {seed}",
            seed=seed,
        )
        for seed in (1234, 1235, 1236)
    ),
    duration_ticks=500,
    sample_interval=25,
    metric_ids=METRIC_IDS,
    initialization_mode=InitializationMode.INDEPENDENT_INITIALIZATION,
)

RESOURCE_PRESSURE = ExperimentSpec(
    identifier="resource-pressure",
    name="Sexual Reproduction Resource Pressure",
    description="Compare reproduction under low, normal, and high food growth.",
    scenario=scenario("resource-pressure-scenario"),
    runs=(
        RunSpec("low-food", "Low Food", runtime_overrides=(ConfigOverride("vegetation.global_food_growth_multiplier", 0.5),)),
        RunSpec("normal-food", "Normal Food"),
        RunSpec("high-food", "High Food", runtime_overrides=(ConfigOverride("vegetation.global_food_growth_multiplier", 2.0),)),
    ),
    duration_ticks=500,
    sample_interval=25,
    metric_ids=METRIC_IDS,
)

MUTATION_SWEEP = ExperimentSpec(
    identifier="mutation-sweep",
    name="Sexual Reproduction Mutation Sweep",
    description="Compare no, low, and moderate mutation pressure from one checkpoint.",
    scenario=scenario("mutation-sweep-scenario"),
    runs=(
        RunSpec("no-mutation", "No Mutation", runtime_overrides=(ConfigOverride("phenotype.vision_radius.mutation_probability", 0.0), ConfigOverride("phenotype.metabolic_rate.mutation_probability", 0.0), ConfigOverride("phenotype.feeding_efficiency.mutation_probability", 0.0))),
        RunSpec("low-mutation", "Low Mutation", runtime_overrides=(ConfigOverride("phenotype.vision_radius.mutation_probability", 0.05), ConfigOverride("phenotype.metabolic_rate.mutation_probability", 0.05), ConfigOverride("phenotype.feeding_efficiency.mutation_probability", 0.05))),
        RunSpec("moderate-mutation", "Moderate Mutation", runtime_overrides=(ConfigOverride("phenotype.vision_radius.mutation_probability", 0.20), ConfigOverride("phenotype.metabolic_rate.mutation_probability", 0.20), ConfigOverride("phenotype.feeding_efficiency.mutation_probability", 0.20))),
    ),
    duration_ticks=500,
    sample_interval=25,
    metric_ids=METRIC_IDS,
)

INITIAL_VARIATION = ExperimentSpec(
    identifier="initial-variation",
    name="Initial Phenotype Variation",
    description="Compare narrow and broad independently initialized trait ranges.",
    scenario=scenario("initial-variation-narrow-scenario"),
    runs=(
        RunSpec("narrow", "Narrow", seed=1234, initialization_overrides=(ConfigOverride("phenotype.vision_radius.initial_minimum", 2), ConfigOverride("phenotype.vision_radius.initial_maximum", 2), ConfigOverride("phenotype.metabolic_rate.initial_minimum", 1.0), ConfigOverride("phenotype.metabolic_rate.initial_maximum", 1.0), ConfigOverride("phenotype.feeding_efficiency.initial_minimum", 1.0), ConfigOverride("phenotype.feeding_efficiency.initial_maximum", 1.0))),
        RunSpec("broad", "Broad", seed=1234, initialization_overrides=(ConfigOverride("phenotype.vision_radius.initial_minimum", 1), ConfigOverride("phenotype.vision_radius.initial_maximum", 8), ConfigOverride("phenotype.metabolic_rate.initial_minimum", 0.5), ConfigOverride("phenotype.metabolic_rate.initial_maximum", 1.5), ConfigOverride("phenotype.feeding_efficiency.initial_minimum", 0.5), ConfigOverride("phenotype.feeding_efficiency.initial_maximum", 1.5))),
    ),
    duration_ticks=500,
    sample_interval=25,
    metric_ids=METRIC_IDS,
    initialization_mode=InitializationMode.INDEPENDENT_INITIALIZATION,
)

STARVATION_MORTALITY = ExperimentSpec(
    identifier="starvation-mortality",
    name="Starvation Mortality",
    description="Compare seeded mortality probabilities after energy depletion.",
    scenario=scenario("starvation-mortality-scenario"),
    runs=(
        RunSpec("low-mortality", "Low Mortality", runtime_overrides=(ConfigOverride("needs.starvation_death_probability", 0.02),)),
        RunSpec("baseline-mortality", "Baseline Mortality"),
        RunSpec("high-mortality", "High Mortality", runtime_overrides=(ConfigOverride("needs.starvation_death_probability", 0.10),)),
    ),
    duration_ticks=500,
    sample_interval=25,
    metric_ids=METRIC_IDS,
)


EXPERIMENTS = {
    "no-reproduction-control": NO_REPRODUCTION_CONTROL,
    "baseline-lifecycle": BASELINE_LIFECYCLE,
    "resource-pressure": RESOURCE_PRESSURE,
    "mutation-sweep": MUTATION_SWEEP,
    "initial-variation": INITIAL_VARIATION,
    "starvation-mortality": STARVATION_MORTALITY,
}
