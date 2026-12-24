from __future__ import annotations

import copy
import hashlib
import json
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any

from eidolon.config import CONFIG, EidolonConfig, config_to_dict
from eidolon.core.clock import SimulationClock
from eidolon.core.rng import RngStreamName, RngStreams
from eidolon.core.simulation import Simulation
from eidolon.experiments.checkpoint import Checkpoint
from eidolon.experiments.spec import ConfigOverride
from eidolon.generation.agent_generator import AgentGenerator
from eidolon.generation.decoration_generator import DecorationGenerator
from eidolon.generation.food_generator import FoodGenerator
from eidolon.generation.world_generator import WorldGenerator


_INITIALIZATION_ALLOWED_PREFIXES = (
    "run.seed",
    "world.",
    "terrain.",
    "biome.",
    "vegetation.global_vegetation_density_multiplier",
    "vegetation.global_initial_food_multiplier",
    "vegetation.biome_base_density",
    "population.initial_agent_spawn_probability",
    "population.initial_population_limit",
    "population.initial_agent_count",
    "population.starting_energy",
    "population.starting_hunger",
    "population.starting_age",
    "population.recent_memory_size",
)

_RUNTIME_ALLOWED_PREFIXES = (
    "vegetation.global_food_growth_multiplier",
    "needs.",
    "mortality.",
    "ai.",
    "reproduction.",
    "phenotype.",
)

_RUN_CONFIGURATION_FORBIDDEN_PREFIXES = (
    "run.render_fps",
    "run.base_simulation_ticks_per_second",
    "run.simulation_speed_presets",
)


@dataclass
class Scenario:
    identifier: str
    config: EidolonConfig
    seed: int | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_config(
        cls,
        identifier: str,
        config: EidolonConfig | None = None,
        seed: int | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> Scenario:
        base = copy.deepcopy(config or CONFIG)
        resolved_seed = base.run.seed if seed is None else seed
        base.run.seed = resolved_seed
        return cls(
            identifier=identifier,
            config=base,
            seed=resolved_seed,
            metadata=dict(metadata or {}),
        )

    def validate(self) -> None:
        if not self.identifier.strip():
            raise ValueError("scenario identifier cannot be empty.")
        if not isinstance(self.config, EidolonConfig):
            raise TypeError("scenario.config must be an EidolonConfig instance.")
        self.config.validate()

    def clone_config(self) -> EidolonConfig:
        return copy.deepcopy(self.config)

    def create_initial_checkpoint(self) -> Checkpoint:
        """Generate the scenario's common initial state exactly once."""
        self.validate()
        simulation = build_initial_simulation(
            config=self.clone_config(),
            seed=self.seed if self.seed is not None else self.config.run.seed,
        )
        return Checkpoint.capture(
            simulation,
            scenario_id=self.identifier,
            config_fingerprint=config_fingerprint(simulation.config),
        )


def classify_override(path: str) -> str:
    """Return ``initialization``, ``runtime`` or raise for an unsupported path."""
    normalized = path.strip()
    if not normalized:
        raise ValueError("configuration override path cannot be empty.")
    if normalized.startswith(_RUN_CONFIGURATION_FORBIDDEN_PREFIXES):
        raise ValueError(
            f"configuration path '{normalized}' is execution-only and cannot be overridden."
        )
    if normalized.startswith("phenotype."):
        if (
            ".initial_" in normalized
            or normalized == "phenotype.female_birth_probability"
        ):
            return "initialization"
        if ".mutation_" in normalized:
            return "runtime"
        raise ValueError(
            f"configuration path '{normalized}' is not a supported phenotype override."
        )
    if normalized.startswith("reproduction."):
        return "runtime"
    if normalized.startswith(_INITIALIZATION_ALLOWED_PREFIXES):
        return "initialization"
    if normalized.startswith(_RUNTIME_ALLOWED_PREFIXES):
        return "runtime"
    raise ValueError(
        f"configuration path '{normalized}' is not an allowed experiment override."
    )


def _resolve_attr_path(root: object, path: str) -> tuple[object, str]:
    parts = path.split(".")
    if not parts or any(not part for part in parts):
        raise ValueError(f"invalid configuration path: {path!r}")
    target = root
    for part in parts[:-1]:
        if not hasattr(target, part):
            raise ValueError(f"unknown configuration path: {path!r}")
        target = getattr(target, part)
    final = parts[-1]
    if not hasattr(target, final):
        raise ValueError(f"unknown configuration path: {path!r}")
    return target, final


def apply_overrides(
    config: EidolonConfig,
    overrides: Iterable[ConfigOverride],
    *,
    expected_kind: str | None = None,
) -> None:
    for override in overrides:
        kind = classify_override(override.path)
        if expected_kind is not None and kind != expected_kind:
            raise ValueError(
                f"override '{override.path}' is classified as {kind}, "
                f"not {expected_kind}."
            )
        target, attribute = _resolve_attr_path(config, override.path)
        current = getattr(target, attribute)
        try:
            setattr(target, attribute, copy.deepcopy(override.value))
        except Exception as exc:
            raise ValueError(
                f"could not set configuration path '{override.path}' "
                f"from value {override.value!r}."
            ) from exc
        _validate_override_value(current, getattr(target, attribute), override.path)


def _validate_override_value(old: object, new: object, path: str) -> None:
    # Reject obvious type changes while allowing normal numeric int/float tuning.
    if old is None or new is None:
        return
    if isinstance(old, bool) != isinstance(new, bool):
        raise ValueError(
            f"configuration override '{path}' changes a boolean field type."
        )
    if isinstance(old, (int, float)) and not isinstance(old, bool):
        if not isinstance(new, (int, float)) or isinstance(new, bool):
            raise TypeError(
                f"configuration override '{path}' requires a numeric value."
            )
        return
    if not isinstance(new, type(old)):
        raise TypeError(
            f"configuration override '{path}' requires a value of type {type(old).__name__}."
        )


def resolve_run_config(
    scenario: Scenario,
    initialization_overrides: Iterable[ConfigOverride] = (),
    runtime_overrides: Iterable[ConfigOverride] = (),
    *,
    seed: int | None = None,
    validate: bool = True,
) -> EidolonConfig:
    config = scenario.clone_config()
    apply_overrides(config, initialization_overrides, expected_kind="initialization")
    if seed is not None:
        config.run.seed = seed
    apply_overrides(config, runtime_overrides, expected_kind="runtime")
    if validate:
        config.validate()
    return config


def config_fingerprint(config: EidolonConfig) -> str:
    payload = json.dumps(
        config_to_dict(config),
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def derive_run_seed(base_seed: int, run_identifier: str) -> int:
    digest = hashlib.sha256(run_identifier.encode("utf-8")).digest()
    offset = int.from_bytes(digest[:8], "big")
    return (base_seed + offset) % (2**32)


def build_initial_simulation(
    config: EidolonConfig,
    seed: int | None = None,
) -> Simulation:
    config.validate()
    resolved_seed = config.run.seed if seed is None else seed
    config.run.seed = resolved_seed

    # Use named RNG streams for generation phase
    rng_streams = RngStreams(resolved_seed)

    world = WorldGenerator(seed=resolved_seed, config=config).generate_world()
    food_rng = rng_streams.get(RngStreamName.FOOD_GEN)
    decoration_rng = rng_streams.get(RngStreamName.DECORATION_GEN)
    agent_rng = rng_streams.get(RngStreamName.AGENT_GEN)

    FoodGenerator(rng=food_rng, config=config).populate(world)
    DecorationGenerator(rng=decoration_rng).populate(world)
    agents = AgentGenerator(rng=agent_rng, config=config).populate(world)

    return Simulation(
        world=world,
        agents=agents,
        clock=SimulationClock(),
        seed=resolved_seed,
        config=config,
        rng_streams=rng_streams,
    )
