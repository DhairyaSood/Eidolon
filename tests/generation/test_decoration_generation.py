from collections import Counter, defaultdict
from random import Random

from eidolon.generation.decoration_generator import (
    DecorationGenerator,
)
from eidolon.generation.food_generator import FoodGenerator
from eidolon.generation.world_generator import WorldGenerator
from eidolon.world.biome import Biome


WIDTH = 200
HEIGHT = 200
SEED = 42


def main() -> None:

    world_generator = WorldGenerator(SEED)

    world = world_generator.generate_world(
        WIDTH,
        HEIGHT,
    )

    # Populate food-producing flora first.
    #
    # The current DecorationGenerator deliberately
    # avoids tiles already occupied by flora.
    food_generator = FoodGenerator(
        Random(SEED),
    )

    food_generator.populate(world)

    decoration_generator = DecorationGenerator(
        Random(SEED),
    )

    decoration_generator.populate(world)

    decoration_counts = Counter()

    # Store decoration counts grouped by biome.
    decoration_by_biome = defaultdict(Counter)

    empty_tiles = 0
    flora_tiles = 0
    decoration_tiles = 0
    overlapping_tiles = 0

    for row in world.tiles:

        for tile in row:

            if tile.flora is not None:
                flora_tiles += 1

            if tile.decoration is not None:

                decoration_tiles += 1

                decoration_counts[
                    tile.decoration
                ] += 1

                decoration_by_biome[
                    tile.biome
                ][tile.decoration] += 1

            if (
                tile.flora is not None
                and tile.decoration is not None
            ):
                overlapping_tiles += 1

            if (
                tile.flora is None
                and tile.decoration is None
            ):
                empty_tiles += 1

    total_tiles = WIDTH * HEIGHT

    print("Decoration distribution:")

    for decoration, count in decoration_counts.items():

        percentage = (
            count / total_tiles
        ) * 100

        print(
            f"{decoration.name:20}"
            f" {count:6}"
            f" ({percentage:6.2f}%)"
        )

    print()

    print("Decorations by biome:")

    for biome, counts in decoration_by_biome.items():

        print(f"\n{biome.name}:")

        for decoration, count in counts.items():

            print(
                f"  {decoration.name:20}"
                f" {count:6}"
            )

    print()

    print(f"Total tiles:       {total_tiles}")
    print(f"Flora tiles:       {flora_tiles}")
    print(f"Decoration tiles:  {decoration_tiles}")
    print(f"Empty tiles:       {empty_tiles}")
    print(f"Overlapping tiles: {overlapping_tiles}")

    # A tile cannot have both flora and decoration
    # under the current v1 rendering model.
    assert overlapping_tiles == 0

    # Decorations should never appear on water
    # because the current rules have no water decorations.
    for row in world.tiles:

        for tile in row:

            if tile.decoration is not None:
                assert tile.biome != Biome.WATER


if __name__ == "__main__":
    main()