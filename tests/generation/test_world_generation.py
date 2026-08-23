from eidolon.generation.world_generator import WorldGenerator
from eidolon.world.position import Position


WIDTH = 80
HEIGHT = 60
SEED = 123


def get_world_signature(world) -> tuple:
    return tuple(
        (
            tile.biome.name if tile.biome is not None else None,
            round(tile.elevation, 8),
            round(tile.temperature, 8),
            round(tile.moisture, 8),
        )
        for row in world.tiles
        for tile in row
    )


def test_world_generation_creates_valid_world() -> None:
    world = WorldGenerator(SEED).generate_world(
        WIDTH,
        HEIGHT,
    )

    assert world.width == WIDTH
    assert world.height == HEIGHT
    assert len(world.tiles) == HEIGHT
    assert all(
        len(row) == WIDTH
        for row in world.tiles
    )

    for row in world.tiles:
        for tile in row:
            assert tile.biome is not None
            assert 0.0 <= tile.elevation <= 1.0
            assert 0.0 <= tile.temperature <= 1.0
            assert 0.0 <= tile.moisture <= 1.0


def test_world_generation_is_deterministic_for_same_seed() -> None:
    world_a = WorldGenerator(SEED).generate_world(
        WIDTH,
        HEIGHT,
    )

    world_b = WorldGenerator(SEED).generate_world(
        WIDTH,
        HEIGHT,
    )

    assert get_world_signature(world_a) == get_world_signature(world_b)


def test_generated_world_accepts_valid_positions() -> None:
    world = WorldGenerator(SEED).generate_world(
        WIDTH,
        HEIGHT,
    )

    tile = world.get_tile(
        Position(
            WIDTH - 1,
            HEIGHT - 1,
        )
    )

    assert tile.biome is not None