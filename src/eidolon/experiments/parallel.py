"""Parallel experiment runner (X-02).

Runs multiple experiment runs in parallel worker processes using
concurrent.futures.ProcessPoolExecutor. Each worker builds its own
Simulation from a picklable work item, ensuring process isolation
and deterministic results per seed.
"""

from __future__ import annotations

import concurrent.futures
import os
import traceback
from dataclasses import dataclass
from typing import Any

from eidolon.config import EidolonConfig, config_to_dict
from eidolon.core.simulation import Simulation
from eidolon.experiments.metrics import (
    MetricRegistry,
    MetricSampler,
    default_metric_registry,
)
from eidolon.experiments.result import ExperimentResult, RunResult, RunStatus
from eidolon.experiments.scenario import (
    Scenario,
    build_initial_simulation,
    config_fingerprint,
    derive_run_seed,
    resolve_run_config,
)
from eidolon.experiments.runner import summarize_simulation
from eidolon.experiments.spec import (
    ConfigOverride,
    ExperimentSpec,
    InitializationMode,
    RunSpec,
)


@dataclass(frozen=True)
class ParallelWorkItem:
    """Picklable work item for a single parallel experiment run."""

    scenario: Scenario
    run_spec: RunSpec
    duration_ticks: int
    sample_interval: int
    metric_ids: tuple[str, ...]
    initialization_mode: str


def _run_worker(item: ParallelWorkItem) -> RunResult:
    """Run a single simulation in a worker process.

    Each worker independently resolves config, builds a Simulation,
    runs it for the specified duration, and collects metrics.
    """
    try:
        scenario = item.scenario
        run_spec = item.run_spec

        base_seed = (
            scenario.seed
            if scenario.seed is not None
            else scenario.config.run.seed
        )

        init_mode = InitializationMode(item.initialization_mode)

        seed = (
            base_seed
            if init_mode is InitializationMode.SHARED_CHECKPOINT
            else (
                run_spec.seed
                if run_spec.seed is not None
                else derive_run_seed(base_seed, run_spec.identifier)
            )
        )

        config = resolve_run_config(
            scenario,
            run_spec.initialization_overrides,
            run_spec.runtime_overrides,
            seed=(
                None
                if init_mode is InitializationMode.SHARED_CHECKPOINT
                else seed
            ),
        )
        fingerprint = config_fingerprint(config)

        metric_registry = default_metric_registry()
        sampler = MetricSampler(
            metric_registry.resolve(item.metric_ids),
            item.sample_interval,
        )

        simulation = build_initial_simulation(config=config, seed=seed)

        initial_summary = summarize_simulation(simulation)
        sampler.sample(simulation)

        for _ in range(item.duration_ticks):
            simulation.step()
            if sampler.should_sample(simulation.clock.tick):
                sampler.sample(simulation)

        sampler.finalize(simulation)
        final_summary = summarize_simulation(simulation)
        metric_series = {
            metric_id: tuple(samples)
            for metric_id, samples in sampler.series.items()
        }
        final_metrics = {
            metric_id: samples[-1].value
            for metric_id, samples in metric_series.items()
            if samples
        }

        return RunResult(
            experiment_id="",
            scenario_id=scenario.identifier,
            run_id=run_spec.identifier,
            label=run_spec.label,
            status=RunStatus.COMPLETED,
            effective_config={},
            config_fingerprint=fingerprint,
            seed=seed,
            initialization_mode=item.initialization_mode,
            initial_state_summary=initial_summary,
            final_state_summary=final_summary,
            metric_series=metric_series,
            final_metrics=final_metrics,
            events=(),
            metadata=dict(run_spec.metadata),
        )

    except Exception:  # noqa: BLE001
        return RunResult.failed(
            experiment_id="",
            scenario_id=item.scenario.identifier,
            run_id=item.run_spec.identifier,
            label=item.run_spec.label,
            effective_config=item.scenario.clone_config(),
            config_fingerprint="",
            seed=0,
            initialization_mode=item.initialization_mode,
            metadata=dict(item.run_spec.metadata),
            exc=traceback.format_exc(),
        )


class ParallelExperimentRunner:
    """Run experiment runs in parallel worker processes.

    Results are returned in submission order regardless of completion
    order. Failed runs do not stop other runs.
    """

    def __init__(self, metric_registry=None):
        self.metric_registry = metric_registry or default_metric_registry()

    def run_parallel(
        self,
        specs: list[tuple[ExperimentSpec, RunSpec]],
        workers: int | None = None,
    ) -> ExperimentResult:
        """Run multiple (ExperimentSpec, RunSpec) pairs in parallel.

        Args:
            specs: List of (ExperimentSpec, RunSpec) tuples to run.
            workers: Number of worker processes. None uses os.cpu_count() - 1.

        Returns:
            ExperimentResult with all run results in submission order.
        """
        if not specs:
            return ExperimentResult(
                experiment_id="",
                scenario_id="",
                name="parallel_batch",
                results=(),
            )

        if workers is None:
            workers = max(1, (os.cpu_count() or 1) - 1)

        # Build work items
        work_items: list[ParallelWorkItem] = []
        for spec, run_spec in specs:
            work_items.append(
                ParallelWorkItem(
                    scenario=spec.scenario,
                    run_spec=run_spec,
                    duration_ticks=spec.duration_ticks,
                    sample_interval=spec.sample_interval,
                    metric_ids=spec.metric_ids,
                    initialization_mode=spec.initialization_mode.value,
                )
            )

        # Run in parallel, preserving submission order
        results: list[RunResult] = []
        with concurrent.futures.ProcessPoolExecutor(
            max_workers=workers
        ) as executor:
            # Submit all work items
            futures = [
                executor.submit(_run_worker, item) for item in work_items
            ]

            # Collect results in submission order
            for future, (spec, run_spec) in zip(futures, specs):
                worker_result = future.result()

                # Fill in fields the worker couldn't set
                if worker_result.status is RunStatus.COMPLETED:
                    try:
                        config = resolve_run_config(
                            spec.scenario,
                            run_spec.initialization_overrides,
                            run_spec.runtime_overrides,
                            seed=(
                                None
                                if spec.initialization_mode
                                is InitializationMode.SHARED_CHECKPOINT
                                else worker_result.seed
                            ),
                        )
                        effective_config = config_to_dict(config)
                    except Exception:  # noqa: BLE001
                        effective_config = {}
                else:
                    effective_config = {}

                completed_result = RunResult(
                    experiment_id=spec.identifier,
                    scenario_id=worker_result.scenario_id,
                    run_id=worker_result.run_id,
                    label=worker_result.label,
                    status=worker_result.status,
                    effective_config=effective_config,
                    config_fingerprint=worker_result.config_fingerprint,
                    seed=worker_result.seed,
                    initialization_mode=worker_result.initialization_mode,
                    initial_state_summary=worker_result.initial_state_summary,
                    final_state_summary=worker_result.final_state_summary,
                    metric_series=worker_result.metric_series,
                    final_metrics=worker_result.final_metrics,
                    events=worker_result.events,
                    metadata=worker_result.metadata,
                    error_type=worker_result.error_type,
                    error_message=worker_result.error_message,
                )
                results.append(completed_result)

        # Use first spec for ExperimentResult metadata
        first_spec = specs[0][0]
        return ExperimentResult(
            experiment_id=first_spec.identifier,
            scenario_id=first_spec.scenario.identifier,
            name=first_spec.name,
            results=tuple(results),
        )