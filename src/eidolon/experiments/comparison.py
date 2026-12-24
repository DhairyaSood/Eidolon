from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from eidolon.experiments.result import RunResult, RunStatus


@dataclass(frozen=True)
class MetricComparison:
    metric_id: str
    values: dict[str, float]
    absolute_differences: dict[str, float]
    relative_differences: dict[str, float | None]
    percentage_differences: dict[str, float | None]


@dataclass(frozen=True)
class Comparison:
    run_ids: tuple[str, ...]
    baseline_run_id: str | None
    metric_comparisons: tuple[MetricComparison, ...]
    common_sample_ticks: tuple[int, ...]
    trajectory_differences: dict[str, dict[str, tuple[tuple[int, float], ...]]]


class ComparisonError(ValueError):
    pass


def compare_results(
    results: Iterable[RunResult],
    *,
    baseline_run_id: str | None = None,
) -> Comparison:
    items = tuple(results)
    if len(items) < 2:
        raise ComparisonError("comparison requires at least two run results.")
    failed = [result for result in items if result.status is not RunStatus.COMPLETED]
    if failed:
        raise ComparisonError(
            "comparison requires completed runs; failed runs: "
            + ", ".join(result.run_id for result in failed)
        )

    run_ids = tuple(result.run_id for result in items)
    if baseline_run_id is not None and baseline_run_id not in run_ids:
        raise ComparisonError(f"unknown baseline run: {baseline_run_id}")
    baseline = baseline_run_id or run_ids[0]
    baseline_result = next(result for result in items if result.run_id == baseline)

    metric_ids = set(baseline_result.final_metrics)
    for result in items[1:]:
        metric_ids &= set(result.final_metrics)
    if not metric_ids:
        raise ComparisonError("runs have no common final metrics.")

    comparisons: list[MetricComparison] = []
    for metric_id in sorted(metric_ids):
        baseline_value = baseline_result.final_metrics[metric_id]
        values = {result.run_id: result.final_metrics[metric_id] for result in items}
        absolute = {
            run_id: value - baseline_value
            for run_id, value in values.items()
        }
        relative = {
            run_id: (
                None
                if baseline_value == 0
                else (value - baseline_value) / baseline_value
            )
            for run_id, value in values.items()
        }
        percentage = {
            run_id: None if rel is None else rel * 100.0
            for run_id, rel in relative.items()
        }
        comparisons.append(
            MetricComparison(
                metric_id=metric_id,
                values=values,
                absolute_differences=absolute,
                relative_differences=relative,
                percentage_differences=percentage,
            )
        )

    common_ticks = _common_ticks(items)
    trajectory = {}
    for metric_id in sorted(metric_ids):
        per_run = {}
        for result in items:
            samples = result.metric_series.get(metric_id, ())
            per_run[result.run_id] = tuple(
                (sample.tick, sample.value)
                for sample in samples
                if sample.tick in common_ticks
            )
        trajectory[metric_id] = per_run

    return Comparison(
        run_ids=run_ids,
        baseline_run_id=baseline_run_id,
        metric_comparisons=tuple(comparisons),
        common_sample_ticks=common_ticks,
        trajectory_differences=trajectory,
    )


def _common_ticks(results: tuple[RunResult, ...]) -> tuple[int, ...]:
    tick_sets = [
        {
            sample.tick
            for result in results
            for series in result.metric_series.values()
            for sample in series
        }
    ]
    if not tick_sets:
        return ()
    # Every metric series is sampled by the same policy in one experiment.
    return tuple(sorted(set.intersection(*tick_sets)))
