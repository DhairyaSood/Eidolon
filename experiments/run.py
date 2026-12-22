"""Run Eidolon research experiments from the command line.

Usage:
    python experiments/run.py food_growth
    python experiments/run.py independent_replication
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path
from types import ModuleType

from eidolon.experiments import (
    ExperimentRunner,
    analyze_results,
    compare_results,
    render_report,
)


ROOT = Path(__file__).resolve().parent
DEFINITIONS_DIR = ROOT / "definitions"


EXPERIMENT_FILES = {
    "food_growth": DEFINITIONS_DIR / "food_growth.py",
    "independent_replication": (
        DEFINITIONS_DIR / "independent_replication.py"
    ),
    "no-reproduction-control": (
        DEFINITIONS_DIR / "sexual_reproduction.py"
    ),
    "baseline-lifecycle": (
        DEFINITIONS_DIR / "sexual_reproduction.py"
    ),
    "resource-pressure": (
        DEFINITIONS_DIR / "sexual_reproduction.py"
    ),
    "mutation-sweep": (
        DEFINITIONS_DIR / "sexual_reproduction.py"
    ),
    "initial-variation": (
        DEFINITIONS_DIR / "sexual_reproduction.py"
    ),
    "starvation-mortality": (
        DEFINITIONS_DIR / "sexual_reproduction.py"
    ),
}


def load_experiment_module(
    path: Path,
    module_name: str,
) -> ModuleType:
    """Load an experiment definition module from disk."""
    if not path.is_file():
        raise FileNotFoundError(
            f"Experiment definition not found: {path}"
        )

    spec = importlib.util.spec_from_file_location(
        module_name,
        path,
    )

    if spec is None or spec.loader is None:
        raise ImportError(
            f"Could not load experiment definition: {path}"
        )

    module = importlib.util.module_from_spec(spec)

    sys.modules[module_name] = module
    spec.loader.exec_module(module)

    return module


def get_experiment(name: str):
    """Load and return the selected ExperimentSpec."""
    path = EXPERIMENT_FILES[name]

    module = load_experiment_module(
        path,
        f"eidolon_user_experiment_{name}",
    )

    try:
        if hasattr(module, "EXPERIMENTS"):
            return module.EXPERIMENTS[name]
        return module.EXPERIMENT
    except AttributeError as exc:
        raise AttributeError(
            f"Experiment definition '{path}' does not "
            f"define an EXPERIMENT object."
        ) from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run an Eidolon research experiment."
    )

    parser.add_argument(
        "experiment",
        choices=sorted(EXPERIMENT_FILES),
        help="Experiment definition to execute.",
    )

    return parser


def run_experiment(name: str) -> int:
    experiment = get_experiment(name)

    print()
    print(f"Running experiment: {experiment.name}")
    print("=" * (22 + len(experiment.name)))
    print()

    runner = ExperimentRunner()
    results = runner.run(experiment)

    baseline_run_id = (
        results.results[0].run_id
        if len(results.results) >= 2
        else None
    )

    comparison = (
        compare_results(
            results.results,
            baseline_run_id=baseline_run_id,
        )
        if len(results.results) >= 2
        else None
    )

    analysis = analyze_results(
        results.results,
    )

    print(
        render_report(
            results,
            comparison=comparison,
            analysis=analysis,
        )
    )

    failed = [
        result
        for result in results.results
        if result.status.name != "COMPLETED"
    ]

    if failed:
        print()
        print(
            f"Experiment completed with "
            f"{len(failed)} failed run(s)."
        )
        return 1

    print()
    print(
        f"Experiment completed successfully: "
        f"{len(results.results)} run(s)."
    )

    return 0


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        return run_experiment(args.experiment)
    except Exception as exc:  # noqa: BLE001
        print(
            f"Experiment failed: "
            f"{type(exc).__name__}: {exc}",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())