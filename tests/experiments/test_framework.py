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


# CLI tests for A-06
import io
import json
import os
import sys
import tempfile
from pathlib import Path

from eidolon.config import EidolonConfig


def test_cli_writes_output_files(tmp_path: Path) -> None:
    """CLI end-to-end test: verify output files exist and parse."""
    import argparse
    from eidolon.run import main as cli_main
    
    # Create a minimal test output directory
    out_dir = tmp_path / "test_run"
    
    # Mock sys.argv for the CLI
    old_argv = sys.argv
    old_stdout = sys.stdout
    
    try:
        sys.argv = [
            "eidolon.run",
            "--seed", "42",
            "--ticks", "50",
            "--out", str(out_dir),
            "--sample-every", "10",
        ]
        sys.stdout = io.StringIO()
        cli_main()
    finally:
        sys.argv = old_argv
        sys.stdout = old_stdout
    
    # Verify output files exist
    assert (out_dir / "config.json").exists()
    assert (out_dir / "metrics.csv").exists()
    assert (out_dir / "events.jsonl").exists()
    assert (out_dir / "final_snapshot.json.gz").exists()
    assert (out_dir / "summary.json").exists()
    
    # Verify config.json is valid JSON
    with open(out_dir / "config.json") as f:
        config = json.load(f)
    assert "run" in config
    assert "world" in config
    
    # Verify metrics.csv has headers and data
    with open(out_dir / "metrics.csv") as f:
        lines = f.readlines()
    assert len(lines) > 1  # Header + at least one data row
    
    # Verify events.jsonl is valid JSON lines
    with open(out_dir / "events.jsonl") as f:
        for line in f:
            if line.strip():
                event = json.loads(line)
                assert "tick" in event or "kind" in event
    
    # Verify summary.json has required fields
    with open(out_dir / "summary.json") as f:
        summary = json.load(f)
    assert "final_tick" in summary
    assert "final_population" in summary
    assert "total_births" in summary
    assert "total_deaths" in summary


def test_cli_same_invocation_gives_identical_metrics(tmp_path: Path) -> None:
    """CLI test: same invocation gives identical metrics.csv."""
    import argparse
    from eidolon.run import main as cli_main
    
    def run_cli(out_dir: Path) -> bytes:
        old_argv = sys.argv
        old_stdout = sys.stdout
        try:
            sys.argv = [
                "eidolon.run",
                "--seed", "123",
                "--ticks", "30",
                "--out", str(out_dir),
                "--sample-every", "5",
            ]
            sys.stdout = io.StringIO()
            cli_main()
        finally:
            sys.argv = old_argv
            sys.stdout = old_stdout
        
        with open(out_dir / "metrics.csv", "rb") as f:
            return f.read()
    
    # First run
    run1_dir = tmp_path / "run1"
    metrics1 = run_cli(run1_dir)
    
    # Second run with same seed
    run2_dir = tmp_path / "run2"
    metrics2 = run_cli(run2_dir)
    
    # Metrics should be identical
    assert metrics1 == metrics2
    
    # Verify final tick matches expected
    with open(run2_dir / "summary.json") as f:
        summary = json.load(f)
    assert summary["final_tick"] == 30
