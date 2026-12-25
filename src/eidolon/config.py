from __future__ import annotations

from dataclasses import (
    dataclass,
    field,
    fields,
    is_dataclass,
)
from enum import Enum
from math import isfinite
from typing import Any

from eidolon.world.biome import Biome


CONFIG_VERSION = 1


def _is_finite_number(value: object) -> bool:
    return (
        not isinstance(value, bool)
        and isinstance(value, (int, float))
        and isfinite(value)
    )


@dataclass
class RunConfig:
    seed: int = 1078
    render_fps: int = 60
    base_simulation_ticks_per_second: float = 5.0
    simulation_speed_presets: tuple[int, ...] = (1, 10, 100)


@dataclass
class WorldConfig:
    width: int = 56
    height: int = 56


@dataclass(frozen=True)
class NoiseConfig:
    scale: float
    octaves: int
    persistence: float
    lacunarity: float

    def validate(self, name: str) -> None:
        if self.scale <= 0:
            raise ValueError(
                f"{name}.scale must be greater than zero."
            )

        if self.octaves <= 0:
            raise ValueError(
                f"{name}.octaves must be greater than zero."
            )

        if not 0.0 < self.persistence <= 1.0:
            raise ValueError(
                f"{name}.persistence must be in (0, 1]."
            )

        if self.lacunarity <= 0:
            raise ValueError(
                f"{name}.lacunarity must be greater than zero."
            )


@dataclass
class TerrainConfig:
    elevation_noise: NoiseConfig = field(
        default_factory=lambda: NoiseConfig(
            70.0,
            4,
            0.5,
            2.0,
        )
    )
    temperature_noise: NoiseConfig = field(
        default_factory=lambda: NoiseConfig(
            150.0,
            3,
            0.5,
            2.0,
        )
    )
    moisture_noise: NoiseConfig = field(
        default_factory=lambda: NoiseConfig(
            120.0,
            3,
            0.5,
            2.0,
        )
    )
    elevation_cooling_factor: float = 0.20
    temperature_variation_amplitude: float = 0.20


@dataclass
class BiomeConfig:
    sea_level: float = 0.40
    tundra_temperature: float = 0.20
    desert_temperature: float = 0.60
    desert_moisture: float = 0.40
    forest_moisture: float = 0.60

    def validate(self) -> None:
        values = {
            "sea_level": self.sea_level,
            "tundra_temperature": self.tundra_temperature,
            "desert_temperature": self.desert_temperature,
            "desert_moisture": self.desert_moisture,
            "forest_moisture": self.forest_moisture,
        }

        for name, value in values.items():
            if not 0.0 <= value <= 1.0:
                raise ValueError(
                    f"biome.{name} must be between 0 and 1."
                )

        if (
            self.tundra_temperature
            >= self.desert_temperature
        ):
            raise ValueError(
                "biome.tundra_temperature must be lower "
                "than biome.desert_temperature."
            )


@dataclass
class VegetationConfig:
    global_vegetation_density_multiplier: float = 1.0
    preferred_temperature: float = 0.55
    temperature_sensitivity: float = 1.0
    global_food_growth_multiplier: float = 1.5
    global_initial_food_multiplier: float = 1.0
    global_decoration_density_multiplier: float = 1.0
    flora_spread_probability: float = 0.01
    biome_base_density: dict[Biome, float] = field(
        default_factory=lambda: {
            Biome.FOREST: 0.70,
            Biome.GRASS: 0.45,
            Biome.DESERT: 0.15,
            Biome.TUNDRA: 0.10,
            Biome.WATER: 0.0,
        }
    )

    def validate(self) -> None:
        if (
            self.global_vegetation_density_multiplier
            < 0.0
        ):
            raise ValueError(
                "vegetation.global_vegetation_density_multiplier "
                "cannot be negative."
            )

        if not 0.0 <= self.preferred_temperature <= 1.0:
            raise ValueError(
                "vegetation.preferred_temperature "
                "must be between 0 and 1."
            )

        if self.temperature_sensitivity < 0.0:
            raise ValueError(
                "vegetation.temperature_sensitivity "
                "cannot be negative."
            )

        if self.global_food_growth_multiplier < 0.0:
            raise ValueError(
                "vegetation.global_food_growth_multiplier "
                "cannot be negative."
            )

        if self.global_initial_food_multiplier < 0.0:
            raise ValueError(
                "vegetation.global_initial_food_multiplier "
                "cannot be negative."
            )

        if self.global_decoration_density_multiplier < 0.0:
            raise ValueError(
                "vegetation.global_decoration_density_multiplier "
                "cannot be negative."
            )

        if not 0.0 <= self.flora_spread_probability <= 1.0:
            raise ValueError(
                "vegetation.flora_spread_probability must be in [0, 1]."
            )

        for biome, density in self.biome_base_density.items():
            if not 0.0 <= density <= 1.0:
                raise ValueError(
                    "vegetation.biome_base_density"
                    f"[{biome.name}] must be between 0 and 1."
                )


@dataclass
class PopulationConfig:
    """Population-level initialization settings."""

    initial_agent_spawn_probability: float = 0.4
    initial_population_limit: int | None = None
    initial_agent_count: int | None = None
    starting_energy: float = 100.0
    starting_hunger: float = 0.0
    starting_age: int = 0
    recent_memory_size: int = 5


@dataclass
class BoundedIntegerTraitConfig:
    minimum: int
    maximum: int
    initial_minimum: int
    initial_maximum: int
    mutation_probability: float
    mutation_step: int

    def validate(self, name: str) -> None:
        values = (
            self.minimum,
            self.maximum,
            self.initial_minimum,
            self.initial_maximum,
            self.mutation_step,
        )
        if any(isinstance(value, bool) or not isinstance(value, int) for value in values):
            raise TypeError(f"{name} bounds and mutation_step must be integers.")
        if not self.minimum <= self.initial_minimum <= self.initial_maximum <= self.maximum:
            raise ValueError(f"{name} initial range must be within its bounds.")
        if not _is_finite_number(self.mutation_probability) or not 0.0 <= self.mutation_probability <= 1.0:
            raise ValueError(f"{name}.mutation_probability must be in [0, 1].")
        if self.mutation_probability > 0.0 and self.mutation_step < 1:
            raise ValueError(f"{name}.mutation_step must be at least 1 when mutation is enabled.")


@dataclass
class BoundedFloatTraitConfig:
    minimum: float
    maximum: float
    initial_minimum: float
    initial_maximum: float
    mutation_probability: float
    mutation_magnitude: float

    def validate(self, name: str) -> None:
        values = (
            self.minimum,
            self.maximum,
            self.initial_minimum,
            self.initial_maximum,
            self.mutation_probability,
            self.mutation_magnitude,
        )
        if not all(_is_finite_number(value) for value in values):
            raise ValueError(f"{name} values must be finite numbers.")
        if not self.minimum <= self.initial_minimum <= self.initial_maximum <= self.maximum:
            raise ValueError(f"{name} initial range must be within its bounds.")
        if not 0.0 <= self.mutation_probability <= 1.0:
            raise ValueError(f"{name}.mutation_probability must be in [0, 1].")
        if self.mutation_magnitude < 0.0:
            raise ValueError(f"{name}.mutation_magnitude cannot be negative.")


@dataclass
class PhenotypeConfig:
    """Default biological characteristics for newly created agents.

    These are initial phenotype values, not mutable physiological
    state. Future reproduction/inheritance will construct new
    Phenotype instances without changing this configuration model.
    """

    vision_radius: BoundedIntegerTraitConfig = field(
        default_factory=lambda: BoundedIntegerTraitConfig(1, 8, 1, 4, 0.05, 1)
    )
    metabolic_rate: BoundedFloatTraitConfig = field(
        default_factory=lambda: BoundedFloatTraitConfig(0.5, 1.5, 0.9, 1.1, 0.05, 0.05)
    )
    feeding_efficiency: BoundedFloatTraitConfig = field(
        default_factory=lambda: BoundedFloatTraitConfig(0.5, 1.5, 0.9, 1.1, 0.05, 0.05)
    )
    female_birth_probability: float = 0.5

    def validate(self) -> None:
        self.vision_radius.validate("phenotype.vision_radius")
        self.metabolic_rate.validate("phenotype.metabolic_rate")
        self.feeding_efficiency.validate("phenotype.feeding_efficiency")
        if not _is_finite_number(self.female_birth_probability) or not 0.0 <= self.female_birth_probability <= 1.0:
            raise ValueError("phenotype.female_birth_probability must be in [0, 1].")


@dataclass
class NeedsConfig:
    """Global physiological rules.

    These values describe the environment-wide biological rules.
    Individual phenotype values modify their effects on each agent.
    """

    hunger_increase_per_tick: float = 0.25
    energy_drain_per_tick: float = 0.5
    maximum_energy: float = 100.0
    maximum_hunger: float = 100.0
    fixed_food_request: float = 1.0
    energy_per_food: float = 1.0
    hunger_reduction_per_food: float = 1.0
    starvation_death_probability: float = 0.05


@dataclass
class MortalityConfig:
    """Stochastic mortality risks outside starvation."""

    random_death_probability: float = 0.00005
    newborn_mortality_probability: float = 0.001
    newborn_mortality_age: int = 50
    old_age_start: int = 800
    old_age_death_probability: float = 0.001

    def validate(self) -> None:
        for name, probability in (
            ("random_death_probability", self.random_death_probability),
            (
                "newborn_mortality_probability",
                self.newborn_mortality_probability,
            ),
            ("old_age_death_probability", self.old_age_death_probability),
        ):
            if (
                not _is_finite_number(probability)
                or not 0.0 <= probability <= 1.0
            ):
                raise ValueError(
                    f"mortality.{name} must be in [0, 1]."
                )

        for name, age in (
            ("newborn_mortality_age", self.newborn_mortality_age),
            ("old_age_start", self.old_age_start),
        ):
            if (
                isinstance(age, bool)
                or not isinstance(age, int)
                or age < 0
            ):
                raise ValueError(
                    f"mortality.{name} must be a non-negative integer."
                )

        if self.old_age_start <= self.newborn_mortality_age:
            raise ValueError(
                "mortality.old_age_start must be after newborn_mortality_age."
            )


@dataclass
class FloraLifecycleConfig:
    """Configuration for flora lifecycle: death and spreading."""

    enabled: bool = False
    base_death_probability: float = 0.0002
    unsuitability_multiplier: float = 5.0

    def validate(self) -> None:
        if not _is_finite_number(self.base_death_probability) or not 0.0 <= self.base_death_probability <= 1.0:
            raise ValueError("flora_lifecycle.base_death_probability must be in [0, 1].")
        if not _is_finite_number(self.unsuitability_multiplier) or self.unsuitability_multiplier < 0:
            raise ValueError("flora_lifecycle.unsuitability_multiplier must be non-negative.")


@dataclass
class ReproductionConfig:
    """Global rules for sexual reproduction and newborn state."""

    maturity_age: int = 50
    maximum_hunger: float = 25.0
    minimum_energy_after_cost: float = 45.0
    parent_energy_cost: float = 20.0
    cooldown_ticks: int = 120
    newborn_energy: float = 30.0
    newborn_hunger: float = 0.0
    drive_increase_per_tick: float = 0.015
    minimum_drive_to_mate: float = 0.8
    conception_probability: float = 0.01
    mate_seeking_probability: float = 0.15


@dataclass
class AIConfig:
    food_weight: float = 1.0
    travel_cost_weight: float = 0.5


@dataclass
class EidolonConfig:
    run: RunConfig = field(default_factory=RunConfig)
    world: WorldConfig = field(default_factory=WorldConfig)
    terrain: TerrainConfig = field(
        default_factory=TerrainConfig
    )
    biome: BiomeConfig = field(
        default_factory=BiomeConfig
    )
    vegetation: VegetationConfig = field(
        default_factory=VegetationConfig
    )
    population: PopulationConfig = field(
        default_factory=PopulationConfig
    )
    flora_lifecycle: FloraLifecycleConfig = field(
        default_factory=FloraLifecycleConfig
    )
    phenotype: PhenotypeConfig = field(
        default_factory=PhenotypeConfig
    )
    needs: NeedsConfig = field(
        default_factory=NeedsConfig
    )
    mortality: MortalityConfig = field(
        default_factory=MortalityConfig
    )
    reproduction: ReproductionConfig = field(
        default_factory=ReproductionConfig
    )
    ai: AIConfig = field(default_factory=AIConfig)

    def validate(self) -> None:
        if self.run.render_fps <= 0:
            raise ValueError(
                "run.render_fps must be greater than zero."
            )

        if self.run.base_simulation_ticks_per_second <= 0:
            raise ValueError(
                "run.base_simulation_ticks_per_second "
                "must be greater than zero."
            )

        if not self.run.simulation_speed_presets:
            raise ValueError(
                "run.simulation_speed_presets cannot be empty."
            )

        if any(
            speed <= 0
            for speed in self.run.simulation_speed_presets
        ):
            raise ValueError(
                "All simulation speed presets must be greater "
                "than zero."
            )

        if self.world.width <= 0:
            raise ValueError(
                "world.width must be greater than zero."
            )

        if self.world.height <= 0:
            raise ValueError(
                "world.height must be greater than zero."
            )

        self.terrain.elevation_noise.validate(
            "terrain.elevation_noise"
        )
        self.terrain.temperature_noise.validate(
            "terrain.temperature_noise"
        )
        self.terrain.moisture_noise.validate(
            "terrain.moisture_noise"
        )

        if self.terrain.elevation_cooling_factor < 0:
            raise ValueError(
                "terrain.elevation_cooling_factor "
                "cannot be negative."
            )

        if self.terrain.temperature_variation_amplitude < 0:
            raise ValueError(
                "terrain.temperature_variation_amplitude "
                "cannot be negative."
            )

        self.biome.validate()
        self.vegetation.validate()
        self.phenotype.validate()

        probability = (
            self.population.initial_agent_spawn_probability
        )

        if not 0.0 <= probability <= 1.0:
            raise ValueError(
                "population.initial_agent_spawn_probability "
                "must be between 0 and 1."
            )

        if (
            self.population.initial_population_limit
            is not None
            and self.population.initial_population_limit <= 0
        ):
            raise ValueError(
                "population.initial_population_limit must "
                "be greater than zero when specified."
            )

        if self.population.starting_energy < 0:
            raise ValueError(
                "population.starting_energy cannot be negative."
            )

        if self.population.starting_hunger < 0:
            raise ValueError(
                "population.starting_hunger cannot be negative."
            )

        if self.population.starting_age < 0:
            raise ValueError(
                "population.starting_age cannot be negative."
            )

        if self.population.recent_memory_size < 0:
            raise ValueError(
                "population.recent_memory_size cannot be negative."
            )

        if self.needs.hunger_increase_per_tick < 0:
            raise ValueError(
                "needs.hunger_increase_per_tick "
                "cannot be negative."
            )

        if self.needs.energy_drain_per_tick < 0:
            raise ValueError(
                "needs.energy_drain_per_tick "
                "cannot be negative."
            )

        if (
            not _is_finite_number(
                self.needs.starvation_death_probability
            )
            or not 0.0
            <= self.needs.starvation_death_probability
            <= 1.0
        ):
            raise ValueError(
                "needs.starvation_death_probability must be in [0, 1]."
            )

        self.mortality.validate()
        self.flora_lifecycle.validate()

        if self.needs.maximum_energy <= 0:
            raise ValueError(
                "needs.maximum_energy must be greater than zero."
            )

        if self.needs.maximum_hunger <= 0:
            raise ValueError(
                "needs.maximum_hunger must be greater than zero."
            )

        if self.needs.fixed_food_request < 0:
            raise ValueError(
                "needs.fixed_food_request cannot be negative."
            )

        if self.needs.energy_per_food < 0:
            raise ValueError(
                "needs.energy_per_food cannot be negative."
            )

        if self.needs.hunger_reduction_per_food < 0:
            raise ValueError(
                "needs.hunger_reduction_per_food "
                "cannot be negative."
            )

        reproduction = self.reproduction

        if (
            isinstance(reproduction.maturity_age, bool)
            or not isinstance(reproduction.maturity_age, int)
            or reproduction.maturity_age < 0
        ):
            raise ValueError(
                "reproduction.maturity_age must be a non-negative integer."
            )

        if (
            isinstance(reproduction.cooldown_ticks, bool)
            or not isinstance(reproduction.cooldown_ticks, int)
            or reproduction.cooldown_ticks < 0
        ):
            raise ValueError(
                "reproduction.cooldown_ticks must be a non-negative integer."
            )

        if (
            not _is_finite_number(reproduction.maximum_hunger)
            or not 0.0
            <= reproduction.maximum_hunger
            <= self.needs.maximum_hunger
        ):
            raise ValueError(
                "reproduction.maximum_hunger must be within needs.maximum_hunger."
            )

        if (
            not _is_finite_number(
                reproduction.minimum_energy_after_cost
            )
            or not 0.0
            <= reproduction.minimum_energy_after_cost
            <= self.needs.maximum_energy
        ):
            raise ValueError(
                "reproduction.minimum_energy_after_cost must be within needs.maximum_energy."
            )

        if (
            not _is_finite_number(reproduction.parent_energy_cost)
            or reproduction.parent_energy_cost < 0.0
        ):
            raise ValueError(
                "reproduction.parent_energy_cost cannot be negative."
            )

        if (
            reproduction.parent_energy_cost
            + reproduction.minimum_energy_after_cost
            > self.needs.maximum_energy
        ):
            raise ValueError(
                "reproduction parent energy requirement cannot exceed needs.maximum_energy."
            )

        if (
            not _is_finite_number(reproduction.newborn_energy)
            or not 0.0
            <= reproduction.newborn_energy
            <= self.needs.maximum_energy
        ):
            raise ValueError(
                "reproduction.newborn_energy must be within needs.maximum_energy."
            )

        if reproduction.newborn_energy > 2 * reproduction.parent_energy_cost:
            raise ValueError(
                "reproduction.newborn_energy cannot exceed total parent energy cost."
            )

        if (
            not _is_finite_number(reproduction.newborn_hunger)
            or not 0.0
            <= reproduction.newborn_hunger
            <= self.needs.maximum_hunger
        ):
            raise ValueError(
                "reproduction.newborn_hunger must be within needs.maximum_hunger."
            )

        for name, value in (
            ("drive_increase_per_tick", reproduction.drive_increase_per_tick),
            ("minimum_drive_to_mate", reproduction.minimum_drive_to_mate),
            ("conception_probability", reproduction.conception_probability),
            ("mate_seeking_probability", reproduction.mate_seeking_probability),
        ):
            if (
                not _is_finite_number(value)
                or not 0.0 <= value <= 1.0
            ):
                raise ValueError(
                    f"reproduction.{name} must be in [0, 1]."
                )

        if (
            self.population.starting_energy
            > self.needs.maximum_energy
        ):
            raise ValueError(
                "population.starting_energy cannot exceed "
                "needs.maximum_energy."
            )

        if (
            self.population.starting_hunger
            > self.needs.maximum_hunger
        ):
            raise ValueError(
                "population.starting_hunger cannot exceed "
                "needs.maximum_hunger."
            )

        if self.ai.food_weight < 0:
            raise ValueError(
                "ai.food_weight cannot be negative."
            )

        if self.ai.travel_cost_weight < 0:
            raise ValueError(
                "ai.travel_cost_weight cannot be negative."
            )


def _canonicalize(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.name

    if is_dataclass(value) and not isinstance(value, type):
        result: dict[str, Any] = {}

        for item in fields(value):
            result[item.name] = _canonicalize(
                getattr(value, item.name)
            )

        return result

    if isinstance(value, dict):
        items = [
            (
                _canonicalize(key),
                _canonicalize(item),
            )
            for key, item in value.items()
        ]

        items.sort(
            key=lambda pair: repr(pair[0])
        )

        return {
            str(key): item
            for key, item in items
        }

    if isinstance(value, (list, tuple)):
        return [
            _canonicalize(item)
            for item in value
        ]

    return value


def config_to_dict(
    config: EidolonConfig,
) -> dict[str, Any]:
    """Return a stable, JSON-friendly configuration representation."""

    if not isinstance(config, EidolonConfig):
        raise TypeError(
            "config must be an EidolonConfig instance."
        )

    return _canonicalize(config)


CONFIG = EidolonConfig()
CONFIG.validate()
