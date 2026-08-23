from __future__ import annotations

from eidolon.config import CONFIG, EidolonConfig
from eidolon.world.tile import Tile


def calculate_vegetation_density(
    tile: Tile,
    config: EidolonConfig | None = None,
) -> float:
    """Calculate the probability that a tile receives vegetation."""

    active_config = config or CONFIG
    if tile.biome is None:
        return 0.0

    base_density = active_config.vegetation.biome_base_density.get(tile.biome, 0.0)
    density = base_density * active_config.vegetation.global_vegetation_density_multiplier

    temperature_distance = abs(
        tile.temperature - active_config.vegetation.preferred_temperature
    )
    temperature_factor = max(
        0.0,
        1.0 - temperature_distance * active_config.vegetation.temperature_sensitivity,
    )

    density *= tile.moisture
    density *= temperature_factor

    return max(0.0, min(1.0, density))
