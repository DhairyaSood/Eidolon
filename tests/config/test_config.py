import pytest

from eidolon.config import (
    AIConfig,
    BiomeConfig,
    BoundedIntegerTraitConfig,
    EidolonConfig,
    MortalityConfig,
    NeedsConfig,
    NoiseConfig,
    PhenotypeConfig,
    ReproductionConfig,
    RunConfig,
    WorldConfig,
)


def test_default_config_is_valid() -> None:
    config = EidolonConfig()

    config.validate()


def test_default_global_config_is_valid() -> None:
    config = EidolonConfig()

    assert config.run.seed == 1078
    assert config.world.width == 56
    assert config.world.height == 56
    assert config.run.base_simulation_ticks_per_second == 5.0
    assert config.population.initial_agent_spawn_probability == 0.4
    assert config.population.initial_population_limit is None
    assert config.needs.starvation_death_probability == 0.05


def test_invalid_world_width_is_rejected() -> None:
    config = EidolonConfig(
        world=WorldConfig(
            width=0,
            height=20,
        )
    )

    with pytest.raises(ValueError, match="world.width"):
        config.validate()


def test_invalid_render_fps_is_rejected() -> None:
    config = EidolonConfig(
        run=RunConfig(
            render_fps=0,
        )
    )

    with pytest.raises(ValueError, match="run.render_fps"):
        config.validate()


def test_invalid_noise_scale_is_rejected() -> None:
    config = EidolonConfig()

    config.terrain.elevation_noise = NoiseConfig(
        scale=0.0,
        octaves=4,
        persistence=0.5,
        lacunarity=2.0,
    )

    with pytest.raises(
        ValueError,
        match="terrain.elevation_noise.scale",
    ):
        config.validate()


def test_invalid_spawn_probability_is_rejected() -> None:
    config = EidolonConfig()

    config.population.initial_agent_spawn_probability = 1.5

    with pytest.raises(
        ValueError,
        match="initial_agent_spawn_probability",
    ):
        config.validate()


def test_non_integer_phenotype_vision_radius_is_rejected() -> None:
    config = EidolonConfig(
        phenotype=PhenotypeConfig(
            vision_radius=BoundedIntegerTraitConfig(
                1,
                8,
                1.5,
                4,
                0.05,
                1,
            )
        )
    )

    with pytest.raises(
        TypeError,
        match="phenotype.vision_radius bounds",
    ):
        config.validate()


def test_invalid_ai_weight_is_rejected() -> None:
    config = EidolonConfig(
        ai=AIConfig(
            food_weight=-1.0,
            travel_cost_weight=0.5,
        )
    )

    with pytest.raises(ValueError, match="ai.food_weight"):
        config.validate()


def test_reproduction_energy_rules_are_validated() -> None:
    config = EidolonConfig(
        reproduction=ReproductionConfig(newborn_energy=50.0)
    )

    with pytest.raises(ValueError, match="newborn_energy"):
        config.validate()


def test_invalid_conception_probability_is_rejected() -> None:
    config = EidolonConfig(
        reproduction=ReproductionConfig(
            conception_probability=-0.1,
        )
    )

    with pytest.raises(
        ValueError,
        match="reproduction.conception_probability",
    ):
        config.validate()


def test_invalid_mate_seeking_probability_is_rejected() -> None:
    config = EidolonConfig(
        reproduction=ReproductionConfig(
            mate_seeking_probability=1.1,
        )
    )

    with pytest.raises(
        ValueError,
        match="reproduction.mate_seeking_probability",
    ):
        config.validate()


def test_invalid_mortality_probability_is_rejected() -> None:
    config = EidolonConfig(
        mortality=MortalityConfig(
            random_death_probability=1.1,
        )
    )

    with pytest.raises(ValueError, match="mortality.random_death_probability"):
        config.validate()


def test_invalid_starvation_death_probability_is_rejected() -> None:
    config = EidolonConfig(
        needs=NeedsConfig(
            starvation_death_probability=1.1
        )
    )

    with pytest.raises(ValueError, match="starvation_death_probability"):
        config.validate()


def test_population_starting_energy_cannot_exceed_maximum() -> None:
    config = EidolonConfig()

    config.population.starting_energy = 150.0

    with pytest.raises(ValueError, match="starting_energy"):
        config.validate()


def test_invalid_biome_thresholds_are_rejected() -> None:
    config = EidolonConfig(
        biome=BiomeConfig(
            tundra_temperature=0.8,
            desert_temperature=0.6,
        )
    )

    with pytest.raises(
        ValueError,
        match="tundra_temperature",
    ):
        config.validate()


def test_negative_vegetation_multiplier_is_rejected() -> None:
    config = EidolonConfig()

    config.vegetation.global_vegetation_density_multiplier = -1.0

    with pytest.raises(
        ValueError,
        match="global_vegetation_density_multiplier",
    ):
        config.validate()


def test_negative_food_growth_multiplier_is_rejected() -> None:
    config = EidolonConfig()

    config.vegetation.global_food_growth_multiplier = -1.0

    with pytest.raises(
        ValueError,
        match="global_food_growth_multiplier",
    ):
        config.validate()


def test_negative_initial_food_multiplier_is_rejected() -> None:
    config = EidolonConfig()

    config.vegetation.global_initial_food_multiplier = -1.0

    with pytest.raises(
        ValueError,
        match="global_initial_food_multiplier",
    ):
        config.validate()


def test_speed_presets_are_valid() -> None:
    config = EidolonConfig()

    assert config.run.simulation_speed_presets == (
        1,
        10,
        100,
    )

    config.validate()
