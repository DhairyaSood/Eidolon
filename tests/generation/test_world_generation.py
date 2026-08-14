from collections import Counter

from eidolon.generation.world_generator import WorldGenerator
from eidolon.world.position import Position


WIDTH = 200
HEIGHT = 200

SEED = 123


def main() -> None:

    generator = WorldGenerator(
        SEED
    )

    world = generator.generate_world(
        WIDTH,
        HEIGHT,
    )

    print(
        f"World size: "
        f"{world.width} x {world.height}"
    )

    biome_counts = Counter()

    for row in world.tiles:

        for tile in row:

            biome_counts[tile.biome] += 1

            assert 0.0 <= tile.elevation <= 1.0
            assert 0.0 <= tile.temperature <= 1.0
            assert 0.0 <= tile.moisture <= 1.0

    total_tiles = WIDTH * HEIGHT

    print("\nBiome distribution:")

    for biome, count in biome_counts.items():

        percentage = (
            count / total_tiles
        ) * 100

        print(
            f"{biome.name:10} "
            f"{count:6} "
            f"({percentage:6.2f}%)"
        )

    sample_position = Position(
        100,
        100,
    )

    sample_tile = world.get_tile(
        sample_position
    )

    print("\nSample tile:")

    print(
        f"  Position:    "
        f"{sample_position}"
    )

    print(
        f"  Biome:       "
        f"{sample_tile.biome.name}"
    )

    print(
        f"  Elevation:   "
        f"{sample_tile.elevation:.3f}"
    )

    print(
        f"  Temperature: "
        f"{sample_tile.temperature:.3f}"
    )

    print(
        f"  Moisture:    "
        f"{sample_tile.moisture:.3f}"
    )

    print(
        f"  Food:        "
        f"{sample_tile.food:.3f}"
    )


if __name__ == "__main__":
    main()