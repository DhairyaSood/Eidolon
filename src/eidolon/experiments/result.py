from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from eidolon.config import EidolonConfig, config_to_dict
from eidolon.experiments.metrics import MetricSample


class RunStatus(str, Enum):
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass(frozen=True)
class RunResult:
    experiment_id: str
    scenario_id: str
    run_id: str
    label: str
    status: RunStatus
    effective_config: dict[str, Any]
    config_fingerprint: str
    seed: int
    initialization_mode: str
    initial_state_summary: dict[str, Any]
    final_state_summary: dict[str, Any]
    metric_series: dict[str, tuple[MetricSample, ...]]
    final_metrics: dict[str, float]
    events: tuple[dict[str, Any], ...] = ()
    metadata: dict[str, Any] = field(default_factory=dict)
    error_type: str | None = None
    error_message: str | None = None

    @classmethod
    def failed(
        cls,
        *,
        experiment_id: str,
        scenario_id: str,
        run_id: str,
        label: str,
        effective_config: EidolonConfig,
        config_fingerprint: str,
        seed: int,
        initialization_mode: str,
        metadata: dict[str, Any],
        exc: BaseException,
        initial_state_summary: dict[str, Any] | None = None,
        metric_series: dict[str, tuple[MetricSample, ...]] | None = None,
    ) -> "RunResult":
        return cls(
            experiment_id=experiment_id,
            scenario_id=scenario_id,
            run_id=run_id,
            label=label,
            status=RunStatus.FAILED,
            effective_config=config_to_dict(effective_config),
            config_fingerprint=config_fingerprint,
            seed=seed,
            initialization_mode=initialization_mode,
            initial_state_summary=dict(initial_state_summary or {}),
            final_state_summary={},
            metric_series=dict(metric_series or {}),
            final_metrics={},
            events=(),
            metadata=dict(metadata),
            error_type=type(exc).__name__,
            error_message=str(exc),
        )

    @property
    def completed(self) -> bool:
        return self.status is RunStatus.COMPLETED


@dataclass(frozen=True)
class ExperimentResult:
    experiment_id: str
    scenario_id: str
    name: str
    results: tuple[RunResult, ...]

    @property
    def completed_results(self) -> tuple[RunResult, ...]:
        return tuple(result for result in self.results if result.completed)
