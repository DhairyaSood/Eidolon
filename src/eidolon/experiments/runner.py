from __future__ import annotations

from dataclasses import dataclass

from eidolon.config import config_to_dict
from eidolon.core.simulation import Simulation
from eidolon.experiments.checkpoint import Checkpoint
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
from eidolon.experiments.spec import ExperimentSpec, InitializationMode, RunSpec


@dataclass(frozen=True)
class RunnerContext:
    scenario: Scenario
    shared_checkpoint: Checkpoint | None


class ExperimentRunner:
    def __init__(self, metric_registry: MetricRegistry | None = None):
        self.metric_registry = metric_registry or default_metric_registry()

    def validate(self, experiment: ExperimentSpec) -> None:
        experiment.validate()
        self.metric_registry.resolve(experiment.metric_ids)

    def run(self, experiment: ExperimentSpec) -> ExperimentResult:
        self.validate(experiment)

        context = RunnerContext(
            scenario=experiment.scenario,
            shared_checkpoint=(
                experiment.scenario.create_initial_checkpoint()
                if experiment.initialization_mode is InitializationMode.SHARED_CHECKPOINT
                else None
            ),
        )

        results: list[RunResult] = []
        for index, run_spec in enumerate(experiment.runs):
            results.append(
                self._run_single(
                    experiment,
                    run_spec,
                    index=index,
                    context=context,
                )
            )

        return ExperimentResult(
            experiment_id=experiment.identifier,
            scenario_id=experiment.scenario.identifier,
            name=experiment.name,
            results=tuple(results),
        )

    def _run_single(
        self,
        experiment: ExperimentSpec,
        run_spec: RunSpec,
        *,
        index: int,
        context: RunnerContext,
    ) -> RunResult:
        scenario = context.scenario
        base_seed = scenario.seed if scenario.seed is not None else scenario.config.run.seed
        seed = (
            base_seed
            if experiment.initialization_mode is InitializationMode.SHARED_CHECKPOINT
            else (
                run_spec.seed
                if run_spec.seed is not None
                else derive_run_seed(base_seed, run_spec.identifier)
            )
        )

        try:
            config = resolve_run_config(
                scenario,
                run_spec.initialization_overrides,
                run_spec.runtime_overrides,
                seed=(None if experiment.initialization_mode is InitializationMode.SHARED_CHECKPOINT else seed),
            )
            fingerprint = config_fingerprint(config)
            initial_summary: dict[str, object]
            sampler = MetricSampler(
                self.metric_registry.resolve(experiment.metric_ids),
                experiment.sample_interval,
            )

            if experiment.initialization_mode is InitializationMode.SHARED_CHECKPOINT:
                assert context.shared_checkpoint is not None
                simulation = context.shared_checkpoint.restore(
                    config,
                    expected_scenario_id=scenario.identifier,
                    expected_config_fingerprint=config_fingerprint(scenario.config),
                )
            else:
                simulation = build_initial_simulation(config=config, seed=seed)

            initial_summary = summarize_simulation(simulation)
            sampler.sample(simulation)

            for _ in range(experiment.duration_ticks):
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
                experiment_id=experiment.identifier,
                scenario_id=scenario.identifier,
                run_id=run_spec.identifier,
                label=run_spec.label,
                status=RunStatus.COMPLETED,
                effective_config=config_to_dict(config),
                config_fingerprint=fingerprint,
                seed=seed,
                initialization_mode=experiment.initialization_mode.value,
                initial_state_summary=initial_summary,
                final_state_summary=final_summary,
                metric_series=metric_series,
                final_metrics=final_metrics,
                events=(),
                metadata=dict(run_spec.metadata),
            )

        except Exception as exc:  # noqa: BLE001
            effective_config = scenario.clone_config()
            try:
                effective_config = resolve_run_config(
                    scenario,
                    run_spec.initialization_overrides,
                    run_spec.runtime_overrides,
                    seed=(None if experiment.initialization_mode is InitializationMode.SHARED_CHECKPOINT else seed),
                )
            except Exception:  # noqa: BLE001, S110
                pass
            return RunResult.failed(
                experiment_id=experiment.identifier,
                scenario_id=scenario.identifier,
                run_id=run_spec.identifier,
                label=run_spec.label,
                effective_config=effective_config,
                config_fingerprint=config_fingerprint(effective_config),
                seed=seed,
                initialization_mode=experiment.initialization_mode.value,
                metadata=dict(run_spec.metadata),
                exc=exc,
            )


def summarize_simulation(simulation: Simulation) -> dict[str, object]:
    alive = [agent for agent in simulation.agents if agent.alive]
    return {
        "tick": simulation.clock.tick,
        "population": len(simulation.agents),
        "alive_population": len(alive),
        "deaths": len(simulation.agents) - len(alive),
        "total_food": sum(
            tile.food
            for row in simulation.world.tiles
            for tile in row
        ),
        "average_energy": (
            sum(agent.energy for agent in alive) / len(alive)
            if alive
            else 0.0
        ),
        "average_hunger": (
            sum(agent.hunger for agent in alive) / len(alive)
            if alive
            else 0.0
        ),
    }
