from __future__ import annotations

from eidolon.experiments.analysis import AnalysisResult
from eidolon.experiments.comparison import Comparison
from eidolon.experiments.result import ExperimentResult, RunStatus


def render_report(
    experiment: ExperimentResult,
    comparison: Comparison | None = None,
    analysis: AnalysisResult | None = None,
) -> str:
    lines = [
        "EIDOLON EXPERIMENT",
        "==================",
        "",
        f"Experiment: {experiment.name}",
        f"Identifier: {experiment.experiment_id}",
        f"Scenario:   {experiment.scenario_id}",
        "",
        "RUNS",
        "----",
    ]

    for result in experiment.results:
        status = result.status.value.upper()
        lines.append(
            f"{result.label:<20} {status:<10} seed={result.seed}"
        )
        if result.status is RunStatus.FAILED:
            lines.append(
                f"  error: {result.error_type}: {result.error_message}"
            )

    if comparison is not None:
        lines.extend(["", "FINAL METRIC COMPARISON", "-----------------------"])
        header = ["Metric"] + list(comparison.run_ids)
        lines.append("  ".join(header))
        for metric in comparison.metric_comparisons:
            row = [metric.metric_id]
            for run_id in comparison.run_ids:
                value = metric.values[run_id]
                if comparison.baseline_run_id and run_id != comparison.baseline_run_id:
                    delta = metric.absolute_differences[run_id]
                    row.append(f"{value:.3f} ({delta:+.3f})")
                else:
                    row.append(f"{value:.3f}")
            lines.append("  ".join(row))

    if analysis is not None:
        lines.extend(["", "ANALYSIS", "--------"])
        for stat in analysis.statistics:
            lines.append(
                f"{stat.metric_id:<35} "
                f"mean={stat.mean:.3f} "
                f"std={stat.standard_deviation:.3f} "
                f"min={stat.minimum:.3f} "
                f"max={stat.maximum:.3f}"
            )
        if analysis.failed_run_ids:
            lines.append(
                "Failed runs: " + ", ".join(analysis.failed_run_ids)
            )

    return "\n".join(lines)
