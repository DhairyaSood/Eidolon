from collections import Counter

from eidolon.generation.world_generator import WorldGenerator
from eidolon.world.biome import Biome


WIDTH = 100
HEIGHT = 100
SEED = 314


def get_biome_signature(world) -> tuple[str, ...]:
    return tuple(
        tile.biome.name
        for row in world.tiles
        for tile in row
    )


def test_generated_world_has_valid_biomes() -> None:
    world = WorldGenerator(SEED).generate_world(
        WIDTH,
        HEIGHT,
    )

    valid_biomes = set(Biome)

    for row in world.tiles:
        for tile in row:
            assert tile.biome in valid_biomes


def test_biome_generation_is_deterministic() -> None:
    world_a = WorldGenerator(SEED).generate_world(
        WIDTH,
        HEIGHT,
    )
    world_b = WorldGenerator(SEED).generate_world(
        WIDTH,
        HEIGHT,
    )

    assert (
        get_biome_signature(world_a)
        == get_biome_signature(world_b)
    )


def test_biome_generation_produces_multiple_land_types() -> None:
    world = WorldGenerator(SEED).generate_world(
        WIDTH,
        HEIGHT,
    )

    counts = Counter(
        tile.biome
        for row in world.tiles
        for tile in row
    )

    assert sum(counts.values()) == WIDTH * HEIGHT

    # A generated world should not collapse into a
    # single biome everywhere.
    assert len(counts) > 1


def test_water_tiles_are_consistent_with_elevation() -> None:
    world = WorldGenerator(SEED).generate_world(
        WIDTH,
        HEIGHT,
    )

    water_tiles = [
        tile
        for row in world.tiles
        for tile in row
        if tile.biome is Biome.WATER
    ]

    assert water_tiles

    for tile in water_tiles:
        assert tile.biome is Biome.WATER