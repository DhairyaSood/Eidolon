from __future__ import annotations

import copy

import pytest

from eidolon.config import CONFIG
from eidolon.experiments import (
    ConfigOverride,
    ExperimentRunner,
    ExperimentSpec,
    InitializationMode,
    RunSpec,
    RunStatus,
    Scenario,
    analyze_results,
    compare_results,
)
from eidolon.experiments.scenario import (
    build_initial_simulation,
    classify_override,
    resolve_run_config,
)


def make_scenario(seed: int = 1234) -> Scenario:
    return Scenario.from_config(
        identifier="test-scenario",
        config=CONFIG,
        seed=seed,
    )


def make_spec(
    scenario: Scenario,
    *,
    mode: InitializationMode = InitializationMode.SHARED_CHECKPOINT,
    runs: tuple[RunSpec, ...] | None = None,
    duration: int = 20,
) -> ExperimentSpec:
    runs = runs or (
        RunSpec(
            identifier="baseline",
            label="Baseline",
        ),
        RunSpec(
            identifier="high-food",
            label="High Food",
            runtime_overrides=(
                ConfigOverride(
                    "vegetation.global_food_growth_multiplier",
                    2.0,
                ),
            ),
        ),
    )

    return ExperimentSpec(
        identifier="food-test",
        name="Food Growth Test",
        description="controlled runtime fork",
        scenario=scenario,
        runs=runs,
        duration_ticks=duration,
        sample_interval=5,
        metric_ids=(
            "population.alive",
            "world.total_food",
            "agent.average_energy",
        ),
        initialization_mode=mode,
    )


def test_shared_checkpoint_runs_are_deterministic_for_identical_conditions() -> None:
    scenario = make_scenario()

    spec = make_spec(
        scenario,
        runs=(
            RunSpec(
                identifier="a",
                label="A",
            ),
            RunSpec(
                identifier="b",
                label="B",
            ),
        ),
    )

    results = ExperimentRunner().run(spec)

    assert all(
        result.status is RunStatus.COMPLETED
        for result in results.results
    )

    assert (
        results.results[0].final_metrics
        == results.results[1].final_metrics
    )

    assert (
        results.results[0].metric_series
        == results.results[1].metric_series
    )


def test_runtime_override_creates_controlled_difference_without_config_leak() -> None:
    scenario = make_scenario()

    original = (
        scenario.config.vegetation.global_food_growth_multiplier
    )

    spec = make_spec(scenario)

    results = ExperimentRunner().run(spec)

    assert (
        scenario.config.vegetation.global_food_growth_multiplier
        == original
    )

    assert (
        CONFIG.vegetation.global_food_growth_multiplier
        == original
    )

    assert (
        results.results[1].effective_config["vegetation"][
            "global_food_growth_multiplier"
        ]
        == 2.0
    )

    assert (
        results.results[0].final_metrics
        != results.results[1].final_metrics
    )


def test_independent_initialization_uses_distinct_seeds_and_states() -> None:
    scenario = make_scenario()

    spec = make_spec(
        scenario,
        mode=InitializationMode.INDEPENDENT_INITIALIZATION,
        runs=(
            RunSpec(
                identifier="one",
                label="One",
                seed=10,
            ),
            RunSpec(
                identifier="two",
                label="Two",
                seed=11,
            ),
        ),
    )

    results = ExperimentRunner().run(spec)

    assert results.results[0].seed == 10
    assert results.results[1].seed == 11

    assert (
        results.results[0].effective_config["run"]["seed"]
        != results.results[1].effective_config["run"]["seed"]
    )


def test_n_run_experiment() -> None:
    scenario = make_scenario()

    runs = tuple(
        RunSpec(
            identifier=f"run-{index}",
            label=f"Run {index}",
        )
        for index in range(4)
    )

    results = ExperimentRunner().run(
        make_spec(
            scenario,
            runs=runs,
        )
    )

    assert len(results.results) == 4

    assert all(
        result.status is RunStatus.COMPLETED
        for result in results.results
    )


def test_shared_checkpoint_rejects_initialization_overrides() -> None:
    scenario = make_scenario()

    spec = make_spec(
        scenario,
        runs=(
            RunSpec(
                identifier="bad",
                label="Bad",
                initialization_overrides=(
                    ConfigOverride(
                        "world.width",
                        40,
                    ),
                ),
            ),
        ),
    )

    with pytest.raises(ValueError):
        ExperimentRunner().run(spec)


def test_phenotype_overrides_are_initialization_only() -> None:
    scenario = make_scenario()

    resolved = resolve_run_config(
        scenario,
        initialization_overrides=(
            ConfigOverride("phenotype.vision_radius.initial_minimum", 4),
            ConfigOverride("phenotype.vision_radius.initial_maximum", 4),
        ),
    )

    assert classify_override("phenotype.vision_radius.initial_minimum") == "initialization"
    assert resolved.phenotype.vision_radius.initial_minimum == 4

    simulation = build_initial_simulation(resolved)

    assert simulation.agents
    assert {
        agent.phenotype.vision_radius
        for agent in simulation.agents
    } == {4}

    with pytest.raises(
        ValueError,
        match="population.starting_vision_radius",
    ):
        classify_override("population.starting_vision_radius")


def test_invalid_override_fails_before_execution() -> None:
    scenario = make_scenario()

    spec = make_spec(
        scenario,
        runs=(
            RunSpec(
                identifier="bad",
                label="Bad",
                runtime_overrides=(
                    ConfigOverride(
                        "does.not.exist",
                        1,
                    ),
                ),
            ),
        ),
    )

    with pytest.raises(ValueError):
        ExperimentRunner().run(spec)


def test_checkpoint_restoration_is_deterministic_and_isolated() -> None:
    scenario = make_scenario()

    checkpoint = scenario.create_initial_checkpoint()

    config_a = scenario.clone_config()
    config_b = copy.deepcopy(config_a)

    simulation_a = checkpoint.restore(config_a)
    simulation_b = checkpoint.restore(config_b)

    assert [
        (agent.identity, agent.phenotype)
        for agent in simulation_a.agents
    ] == [
        (agent.identity, agent.phenotype)
        for agent in simulation_b.agents
    ]

    for _ in range(10):
        simulation_a.step()
        simulation_b.step()

    assert (
        simulation_a.clock.tick
        == simulation_b.clock.tick
    )

    assert (
        simulation_a.random.getstate()
        == simulation_b.random.getstate()
    )

    if simulation_a.agents:
        original_b_position = simulation_b.agents[0].position

        simulation_a.agents[0].position = type(
            original_b_position
        )(999, 999)

        assert (
            simulation_b.agents[0].position
            == original_b_position
        )

    original_b_food = simulation_b.world.tiles[0][0].food

    simulation_a.world.tiles[0][0].food += 1.0

    assert (
        simulation_b.world.tiles[0][0].food
        == original_b_food
    )


def test_comparison_and_analysis() -> None:
    scenario = make_scenario()

    results = ExperimentRunner().run(
        make_spec(scenario)
    )

    comparison = compare_results(
        results.results,
        baseline_run_id="baseline",
    )

    assert comparison.metric_comparisons

    analysis = analyze_results(
        results.results
    )

    assert (
        analysis.completed_run_ids
        == ("baseline", "high-food")
    )

    assert analysis.statistics


def test_failed_run_does_not_destroy_successful_runs() -> None:
    scenario = make_scenario()

    spec = make_spec(
        scenario,
        runs=(
            RunSpec(
                identifier="good",
                label="Good",
            ),
            RunSpec(
                identifier="bad",
                label="Bad",
                runtime_overrides=(
                    ConfigOverride(
                        "needs.maximum_hunger",
                        -1.0,
                    ),
                ),
            ),
        ),
    )

    results = ExperimentRunner().run(spec)

    assert (
        results.results[0].status
        is RunStatus.COMPLETED
    )

    assert (
        results.results[1].status
        is RunStatus.FAILED
    )
