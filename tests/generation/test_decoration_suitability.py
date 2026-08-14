from eidolon.generation.decoration_suitability import (
    get_decoration_suitability,
    get_suitable_decoration_rules,
)
from eidolon.world.biome import Biome
from eidolon.world.tile import Tile


def print_suitable_decorations(tile: Tile) -> None:
    rules = get_suitable_decoration_rules(tile)

    print(
        f"\nBiome={tile.biome.name}"
        f" Temperature={tile.temperature}"
        f" Moisture={tile.moisture}"
    )

    if not rules:
        print("  No suitable decorations.")
        return

    for rule in rules:
        suitability = get_decoration_suitability(
            tile,
            rule,
        )

        print(
            f"  {rule.decoration.name:20}"
            f" | suitability={suitability:.3f}"
            f" | weight={rule.weight}"
            f" | density={rule.density}"
        )


def main() -> None:

    grass_tile = Tile(
        biome=Biome.GRASS,
        temperature=0.65,
        moisture=0.60,
    )

    forest_tile = Tile(
        biome=Biome.FOREST,
        temperature=0.60,
        moisture=0.80,
    )

    desert_tile = Tile(
        biome=Biome.DESERT,
        temperature=0.90,
        moisture=0.20,
    )

    tundra_tile = Tile(
        biome=Biome.TUNDRA,
        temperature=0.20,
        moisture=0.50,
    )

    water_tile = Tile(
        biome=Biome.WATER,
        temperature=0.60,
        moisture=0.80,
    )

    print_suitable_decorations(grass_tile)
    print_suitable_decorations(forest_tile)
    print_suitable_decorations(desert_tile)
    print_suitable_decorations(tundra_tile)
    print_suitable_decorations(water_tile)


if __name__ == "__main__":
    main()