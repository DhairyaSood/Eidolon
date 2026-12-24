from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from math import sqrt
from statistics import mean, median

from eidolon.experiments.comparison import Comparison
from eidolon.experiments.result import RunResult, RunStatus


@dataclass(frozen=True)
class MetricStatistics:
    metric_id: str
    count: int
    mean: float
    median: float
    minimum: float
    maximum: float
    range: float
    variance: float
    standard_deviation: float


@dataclass(frozen=True)
class AnalysisResult:
    statistics: tuple[MetricStatistics, ...]
    completed_run_ids: tuple[str, ...]
    failed_run_ids: tuple[str, ...]


def analyze_results(results: Iterable[RunResult]) -> AnalysisResult:
    items = tuple(results)
    completed = tuple(result for result in items if result.status is RunStatus.COMPLETED)
    failed = tuple(result for result in items if result.status is not RunStatus.COMPLETED)

    metric_ids: set[str] = set()
    for result in completed:
        metric_ids.update(result.final_metrics)

    statistics: list[MetricStatistics] = []
    for metric_id in sorted(metric_ids):
        values = [
            result.final_metrics[metric_id]
            for result in completed
            if metric_id in result.final_metrics
        ]
        if not values:
            continue
        average = mean(values)
        variance = (
            sum((value - average) ** 2 for value in values) / len(values)
        )
        statistics.append(
            MetricStatistics(
                metric_id=metric_id,
                count=len(values),
                mean=average,
                median=median(values),
                minimum=min(values),
                maximum=max(values),
                range=max(values) - min(values),
                variance=variance,
                standard_deviation=sqrt(variance),
            )
        )

    return AnalysisResult(
        statistics=tuple(statistics),
        completed_run_ids=tuple(result.run_id for result in completed),
        failed_run_ids=tuple(result.run_id for result in failed),
    )


def analyze_comparison(comparison: Comparison) -> AnalysisResult:
    """Convenience placeholder for callers that already computed a Comparison.

    The comparison contains deltas, while ``analyze_results`` remains the primary
    statistics entry point for replicated runs. This function converts the baseline
    deltas into lightweight synthetic results for simple aggregate analysis.
    """
    if comparison.baseline_run_id is None:
        raise ValueError("analyze_comparison requires a baseline run id.")

    synthetic: list[RunResult] = []
    for run_id in comparison.run_ids:
        metrics = {
            metric.metric_id: metric.absolute_differences[run_id]
            for metric in comparison.metric_comparisons
        }
        synthetic.append(
            RunResult(
                experiment_id="comparison",
                scenario_id="comparison",
                run_id=run_id,
                label=run_id,
                status=RunStatus.COMPLETED,
                effective_config={},
                config_fingerprint="",
                seed=0,
                initialization_mode="comparison",
                initial_state_summary={},
                final_state_summary={},
                metric_series={},
                final_metrics=metrics,
            )
        )
    return analyze_results(synthetic)
