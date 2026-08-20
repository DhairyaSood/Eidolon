from eidolon.config import CONFIG
from eidolon.world.tile import Tile


def calculate_vegetation_density(
    tile: Tile,
) -> float:
    """
    Calculate the probability that a tile receives vegetation.

    The model is:

        biome baseline
        × global density multiplier
        × moisture factor
        × temperature suitability

    The final value is clamped to [0, 1].
    """

    if tile.biome is None:
        return 0.0

    base_density = (
        CONFIG.vegetation
        .biome_base_density
        .get(
            tile.biome,
            0.0,
        )
    )

    density = (
        base_density
        * CONFIG.vegetation
        .global_vegetation_density_multiplier
    )

    moisture_factor = tile.moisture

    temperature_distance = abs(
        tile.temperature
        - CONFIG.vegetation.preferred_temperature
    )

    temperature_factor = max(
        0.0,
        1.0
        - (
            temperature_distance
            * CONFIG.vegetation
            .temperature_sensitivity
        ),
    )

    density *= moisture_factor
    density *= temperature_factor

    return max(
        0.0,
        min(
            1.0,
            density,
        ),
    )