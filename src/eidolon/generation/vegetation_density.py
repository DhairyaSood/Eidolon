from eidolon.world.biome import Biome
from eidolon.world.tile import Tile


BASE_DENSITY: dict[Biome, float] = {
    Biome.FOREST: 0.70,
    Biome.GRASS: 0.45,
    Biome.DESERT: 0.15,
    Biome.TUNDRA: 0.10,
    Biome.WATER: 0.0,
}


def calculate_vegetation_density(tile: Tile) -> float:
    if tile.biome is None:
        return 0.0

    density = BASE_DENSITY.get(
        tile.biome,
        0.0,
    )

    # Moisture strongly affects vegetation growth.
    moisture_factor = tile.moisture

    # Extreme temperatures reduce vegetation density.
    temperature_factor = 1.0 - abs(
        tile.temperature - 0.55
    )

    density *= moisture_factor
    density *= temperature_factor

    return max(
        0.0,
        min(1.0, density),
    )