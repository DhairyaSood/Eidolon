"""Tests for X-02: Parallel experiment runner."""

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
)
from eidolon.experiments.parallel import ParallelExperimentRunner
from eidolon.experiments.scenario import (
    build_initial_simulation,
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


def make_specs(scenario: Scenario, count: int = 3) -> list[tuple[ExperimentSpec, RunSpec]]:
    """Create multiple (spec, run_spec) pairs for parallel testing."""
    specs = []
    for i in range(count):
        spec = make_spec(
            scenario,
            duration=10,
            runs=(
                RunSpec(
                    identifier=f"run-{i}",
                    label=f"Run {i}",
                ),
            ),
        )
        specs.append((spec, spec.runs[0]))
    return specs


def test_parallel_results_equal_serial_results():
    """Parallel results equal serial results exactly."""
    scenario = make_scenario()
    spec = make_spec(scenario, duration=10)

    # Serial results
    serial_runner = ExperimentRunner()
    serial_result = serial_runner.run(spec)

    # Parallel results - run each run_spec separately
    parallel_runner = ParallelExperimentRunner()
    specs = [(spec, run_spec) for run_spec in spec.runs]
    parallel_result = parallel_runner.run_parallel(specs, workers=2)

    # Same number of results
    assert len(serial_result.results) == len(parallel_result.results)

    # Each parallel result matches the corresponding serial result
    for serial, parallel in zip(serial_result.results, parallel_result.results):
        assert serial.status is RunStatus.COMPLETED
        assert parallel.status is RunStatus.COMPLETED
        assert serial.final_metrics == parallel.final_metrics
        assert serial.metric_series == parallel.metric_series
        assert serial.seed == parallel.seed


def test_parallel_preserves_submission_order():
    """Results are returned in submission order regardless of completion order."""
    scenario = make_scenario()
    specs = make_specs(scenario, count=4)

    parallel_runner = ParallelExperimentRunner()
    result = parallel_runner.run_parallel(specs, workers=2)

    # Results should be in submission order
    for i, run_result in enumerate(result.results):
        assert run_result.run_id == f"run-{i}"
        assert run_result.label == f"Run {i}"


def test_parallel_failure_isolation():
    """A failing run does not stop other runs."""
    scenario = make_scenario()

    # One good run, one bad run
    good_spec = make_spec(
        scenario,
        duration=10,
        runs=(
            RunSpec(
                identifier="good",
                label="Good",
            ),
        ),
    )
    bad_spec = make_spec(
        scenario,
        duration=10,
        runs=(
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

    parallel_runner = ParallelExperimentRunner()
    specs = [(good_spec, good_spec.runs[0]), (bad_spec, bad_spec.runs[0])]
    result = parallel_runner.run_parallel(specs, workers=2)

    assert len(result.results) == 2
    assert result.results[0].status is RunStatus.COMPLETED
    assert result.results[1].status is RunStatus.FAILED
    assert result.results[1].error_type is not None
    assert result.results[1].error_message is not None


def test_parallel_default_workers():
    """Default workers uses CPU count minus one."""
    scenario = make_scenario()
    specs = make_specs(scenario, count=2)

    parallel_runner = ParallelExperimentRunner()
    result = parallel_runner.run_parallel(specs, workers=None)

    assert len(result.results) == 2
    assert all(r.status is RunStatus.COMPLETED for r in result.results)


def test_parallel_empty_specs():
    """Empty specs list returns empty result."""
    parallel_runner = ParallelExperimentRunner()
    result = parallel_runner.run_parallel([], workers=2)

    assert result.results == ()
    assert result.name == "parallel_batch"


def test_parallel_independent_initialization():
    """Parallel with independent initialization uses distinct seeds."""
    scenario = make_scenario()

    spec1 = make_spec(
        scenario,
        mode=InitializationMode.INDEPENDENT_INITIALIZATION,
        duration=10,
        runs=(
            RunSpec(
                identifier="one",
                label="One",
                seed=10,
            ),
        ),
    )
    spec2 = make_spec(
        scenario,
        mode=InitializationMode.INDEPENDENT_INITIALIZATION,
        duration=10,
        runs=(
            RunSpec(
                identifier="two",
                label="Two",
                seed=11,
            ),
        ),
    )

    parallel_runner = ParallelExperimentRunner()
    specs = [(spec1, spec1.runs[0]), (spec2, spec2.runs[0])]
    result = parallel_runner.run_parallel(specs, workers=2)

    assert result.results[0].seed == 10
    assert result.results[1].seed == 11