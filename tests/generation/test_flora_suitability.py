from eidolon.generation.flora_suitability import (
    get_suitable_flora_rules,
    get_flora_suitability
)
from eidolon.world.biome import Biome
from eidolon.world.tile import Tile


def print_suitable_flora(tile: Tile) -> None:
    rules = get_suitable_flora_rules(tile)

    print(
        f"\nBiome={tile.biome.name}"
        f" Temperature={tile.temperature}"
        f" Moisture={tile.moisture}"
    )

    if not rules:
        print("  No suitable flora.")
        return

    for rule in rules:
        
        suitability = get_flora_suitability(
            tile,
            rule,
        )
        
        print(
            f"  {rule.flora.name}"
            f" | suitability={suitability:.3f}"
            f" | weight={rule.weight}"
            f" | capacity={rule.food_capacity}"
            f" | growth={rule.food_growth_rate}"
        )


def main() -> None:
    forest_tile = Tile(
        biome=Biome.FOREST,
        temperature=0.70,
        moisture=0.80,
    )

    desert_tile = Tile(
        biome=Biome.DESERT,
        temperature=0.90,
        moisture=0.20,
    )

    tundra_tile = Tile(
        biome=Biome.TUNDRA,
        temperature=0.30,
        moisture=0.50,
    )

    water_tile = Tile(
        biome=Biome.WATER,
        temperature=0.70,
        moisture=0.80,
    )

    print_suitable_flora(forest_tile)
    print_suitable_flora(desert_tile)
    print_suitable_flora(tundra_tile)
    print_suitable_flora(water_tile)


if __name__ == "__main__":
    main()