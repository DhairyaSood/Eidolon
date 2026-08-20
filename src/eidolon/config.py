from __future__ import annotations

from dataclasses import dataclass, field

from eidolon.world.biome import Biome


CONFIG_VERSION = 1


# ============================================================================
# RUN / TIME
# ============================================================================


@dataclass
class RunConfig:
    """
    Parameters controlling one simulation execution.
    """

    seed: int = 1078

    render_fps: int = 60

    base_simulation_ticks_per_second: float = 5.0

    simulation_speed_presets: tuple[int, ...] = (
        1,
        10,
        100,
    )


# ============================================================================
# WORLD
# ============================================================================


@dataclass
class WorldConfig:
    """
    Parameters controlling world dimensions.
    """

    width: int = 30
    height: int = 20


# ============================================================================
# TERRAIN / ENVIRONMENT
# ============================================================================


@dataclass(frozen=True)
class NoiseConfig:
    """
    Perlin-noise parameters for one environmental layer.
    """

    scale: float
    octaves: int
    persistence: float
    lacunarity: float

    def validate(
        self,
        name: str,
    ) -> None:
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
    """
    Parameters controlling the current simplified environment.
    """

    elevation_noise: NoiseConfig = field(
        default_factory=lambda: NoiseConfig(
            scale=70.0,
            octaves=4,
            persistence=0.5,
            lacunarity=2.0,
        )
    )

    temperature_noise: NoiseConfig = field(
        default_factory=lambda: NoiseConfig(
            scale=150.0,
            octaves=3,
            persistence=0.5,
            lacunarity=2.0,
        )
    )

    moisture_noise: NoiseConfig = field(
        default_factory=lambda: NoiseConfig(
            scale=120.0,
            octaves=3,
            persistence=0.5,
            lacunarity=2.0,
        )
    )

    elevation_cooling_factor: float = 0.20

    temperature_variation_amplitude: float = 0.20


# ============================================================================
# BIOMES
# ============================================================================


@dataclass
class BiomeConfig:
    """
    Thresholds used by the current biome classifier.

    These values describe the current simplified environmental model.
    """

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


# ============================================================================
# VEGETATION / RESOURCES
# ============================================================================


@dataclass
class VegetationConfig:
    """
    Global vegetation and resource tuning.

    Per-flora ecological definitions remain in flora_rules.py.
    """

    global_vegetation_density_multiplier: float = 1.0

    preferred_temperature: float = 0.55

    temperature_sensitivity: float = 1.0

    global_food_growth_multiplier: float = 1.0

    global_initial_food_multiplier: float = 1.0

    global_decoration_density_multiplier: float = 1.0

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

        if (
            self.global_food_growth_multiplier
            < 0.0
        ):
            raise ValueError(
                "vegetation.global_food_growth_multiplier "
                "cannot be negative."
            )

        if (
            self.global_initial_food_multiplier
            < 0.0
        ):
            raise ValueError(
                "vegetation.global_initial_food_multiplier "
                "cannot be negative."
            )

        if (
            self.global_decoration_density_multiplier
            < 0.0
        ):
            raise ValueError(
                "vegetation.global_decoration_density_multiplier "
                "cannot be negative."
            )

        for biome, density in self.biome_base_density.items():
            if not 0.0 <= density <= 1.0:
                raise ValueError(
                    f"vegetation.biome_base_density[{biome.name}] "
                    "must be between 0 and 1."
                )


# ============================================================================
# POPULATION / INITIAL AGENT STATE
# ============================================================================


@dataclass
class PopulationConfig:
    """
    Parameters controlling initial population generation.

    Some values here are explicitly prototype values. They will eventually
    be replaced or superseded by the biological phenotype system.
    """

    initial_agent_spawn_probability: float = 0.05

    initial_population_limit: int | None = None

    starting_energy: float = 100.0

    starting_hunger: float = 0.0

    starting_age: int = 0

    starting_vision_radius: int = 2

    recent_memory_size: int = 5


# ============================================================================
# CURRENT PROTOTYPE NEEDS / PHYSIOLOGY
# ============================================================================


@dataclass
class NeedsConfig:
    """
    Current prototype physiology.

    These parameters exist so the current simulation is configurable.
    The later trait-driven biology system will replace these fixed rules.
    """

    hunger_increase_per_tick: float = 0.25

    energy_drain_per_tick: float = 0.5

    maximum_energy: float = 100.0

    maximum_hunger: float = 100.0

    fixed_food_request: float = 1.0

    energy_per_food: float = 1.0

    hunger_reduction_per_food: float = 1.0


# ============================================================================
# AI
# ============================================================================


@dataclass
class AIConfig:
    """
    Current decision-making parameters.
    """

    food_weight: float = 1.0

    travel_cost_weight: float = 0.5


# ============================================================================
# ROOT CONFIGURATION
# ============================================================================


@dataclass
class EidolonConfig:
    """
    Complete configuration for the currently implemented simulation.

    Future biological configuration will be added only when the underlying
    systems are actually designed and implemented.
    """

    run: RunConfig = field(
        default_factory=RunConfig
    )

    world: WorldConfig = field(
        default_factory=WorldConfig
    )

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

    needs: NeedsConfig = field(
        default_factory=NeedsConfig
    )

    ai: AIConfig = field(
        default_factory=AIConfig
    )

    def validate(self) -> None:
        """
        Validate the complete active configuration.
        """

        # ------------------------------------------------------------
        # Run
        # ------------------------------------------------------------

        if self.run.render_fps <= 0:
            raise ValueError(
                "run.render_fps must be greater than zero."
            )

        if (
            self.run
            .base_simulation_ticks_per_second
            <= 0
        ):
            raise ValueError(
                "run.base_simulation_ticks_per_second "
                "must be greater than zero."
            )

        if not self.run.simulation_speed_presets:
            raise ValueError(
                "run.simulation_speed_presets "
                "cannot be empty."
            )

        if any(
            speed <= 0
            for speed in self.run.simulation_speed_presets
        ):
            raise ValueError(
                "All simulation speed presets must "
                "be greater than zero."
            )

        # ------------------------------------------------------------
        # World
        # ------------------------------------------------------------

        if self.world.width <= 0:
            raise ValueError(
                "world.width must be greater than zero."
            )

        if self.world.height <= 0:
            raise ValueError(
                "world.height must be greater than zero."
            )

        # ------------------------------------------------------------
        # Terrain
        # ------------------------------------------------------------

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

        if (
            self.terrain.temperature_variation_amplitude
            < 0
        ):
            raise ValueError(
                "terrain.temperature_variation_amplitude "
                "cannot be negative."
            )

        # ------------------------------------------------------------
        # Biomes
        # ------------------------------------------------------------

        self.biome.validate()

        # ------------------------------------------------------------
        # Vegetation
        # ------------------------------------------------------------

        self.vegetation.validate()

        # ------------------------------------------------------------
        # Population
        # ------------------------------------------------------------

        probability = (
            self.population
            .initial_agent_spawn_probability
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
                "population.initial_population_limit "
                "must be greater than zero when specified."
            )

        if self.population.starting_energy < 0:
            raise ValueError(
                "population.starting_energy "
                "cannot be negative."
            )

        if self.population.starting_hunger < 0:
            raise ValueError(
                "population.starting_hunger "
                "cannot be negative."
            )

        if self.population.starting_age < 0:
            raise ValueError(
                "population.starting_age "
                "cannot be negative."
            )

        if self.population.starting_vision_radius < 0:
            raise ValueError(
                "population.starting_vision_radius "
                "cannot be negative."
            )

        if self.population.recent_memory_size < 0:
            raise ValueError(
                "population.recent_memory_size "
                "cannot be negative."
            )

        # ------------------------------------------------------------
        # Needs
        # ------------------------------------------------------------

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

        if self.needs.maximum_energy <= 0:
            raise ValueError(
                "needs.maximum_energy "
                "must be greater than zero."
            )

        if self.needs.maximum_hunger <= 0:
            raise ValueError(
                "needs.maximum_hunger "
                "must be greater than zero."
            )

        if self.needs.fixed_food_request < 0:
            raise ValueError(
                "needs.fixed_food_request "
                "cannot be negative."
            )

        if self.needs.energy_per_food < 0:
            raise ValueError(
                "needs.energy_per_food "
                "cannot be negative."
            )

        if (
            self.needs.hunger_reduction_per_food
            < 0
        ):
            raise ValueError(
                "needs.hunger_reduction_per_food "
                "cannot be negative."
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

        # ------------------------------------------------------------
        # AI
        # ------------------------------------------------------------

        if self.ai.food_weight < 0:
            raise ValueError(
                "ai.food_weight cannot be negative."
            )

        if self.ai.travel_cost_weight < 0:
            raise ValueError(
                "ai.travel_cost_weight cannot be negative."
            )


CONFIG = EidolonConfig()

CONFIG.validate()