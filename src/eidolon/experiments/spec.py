from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import TYPE_CHECKING, Any


if TYPE_CHECKING:
    from eidolon.experiments.scenario import Scenario


class InitializationMode(StrEnum):
    SHARED_CHECKPOINT = "shared_checkpoint"
    INDEPENDENT_INITIALIZATION = "independent_initialization"


@dataclass(frozen=True)
class ConfigOverride:
    path: str
    value: Any


@dataclass(frozen=True)
class RunSpec:
    identifier: str
    label: str
    initialization_overrides: tuple[ConfigOverride, ...] = ()
    runtime_overrides: tuple[ConfigOverride, ...] = ()
    seed: int | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def all_overrides(self) -> tuple[ConfigOverride, ...]:
        return (
            self.initialization_overrides
            + self.runtime_overrides
        )


@dataclass(frozen=True)
class ExperimentSpec:
    identifier: str
    name: str
    description: str
    scenario: Scenario
    runs: tuple[RunSpec, ...]
    duration_ticks: int
    sample_interval: int
    metric_ids: tuple[str, ...] = ()
    initialization_mode: InitializationMode = (
        InitializationMode.SHARED_CHECKPOINT
    )
    collect_events: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)

    def validate(self) -> None:
        if not self.identifier.strip():
            raise ValueError(
                "experiment identifier cannot be empty."
            )

        if not self.name.strip():
            raise ValueError(
                "experiment name cannot be empty."
            )

        if not self.runs:
            raise ValueError(
                "experiment must contain at least one run."
            )

        if self.duration_ticks < 0:
            raise ValueError(
                "duration_ticks cannot be negative."
            )

        if self.sample_interval <= 0:
            raise ValueError(
                "sample_interval must be greater than zero."
            )

        identifiers: set[str] = set()

        for run in self.runs:
            if not run.identifier.strip():
                raise ValueError(
                    "run identifier cannot be empty."
                )

            if run.identifier in identifiers:
                raise ValueError(
                    f"duplicate run identifier: "
                    f"{run.identifier}"
                )

            identifiers.add(run.identifier)

            if (
                self.initialization_mode
                is InitializationMode.SHARED_CHECKPOINT
            ):
                if run.initialization_overrides:
                    raise ValueError(
                        "shared-checkpoint experiments cannot "
                        "use run-specific initialization "
                        "overrides; put common initialization "
                        "in the Scenario."
                    )

                if run.seed is not None:
                    raise ValueError(
                        "shared-checkpoint runs cannot override "
                        "their seed because the checkpoint "
                        "includes the simulation RNG state."
                    )

        self.scenario.validate()

        # Validate every override path and resulting configuration
        # before any simulation is generated. Runtime execution
        # errors are handled per run, but malformed experiment
        # definitions should fail at the boundary.
        from eidolon.experiments.scenario import (
            derive_run_seed,
            resolve_run_config,
        )

        base_seed = (
            self.scenario.seed
            if self.scenario.seed is not None
            else self.scenario.config.run.seed
        )

        for run in self.runs:
            seed = (
                None
                if (
                    self.initialization_mode
                    is InitializationMode.SHARED_CHECKPOINT
                )
                else (
                    run.seed
                    if run.seed is not None
                    else derive_run_seed(
                        base_seed,
                        run.identifier,
                    )
                )
            )

            resolve_run_config(
                self.scenario,
                run.initialization_overrides,
                run.runtime_overrides,
                seed=seed,
                validate=False,
            )