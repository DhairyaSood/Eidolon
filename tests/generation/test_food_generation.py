from random import Random

from eidolon.generation.food_generator import FoodGenerator
from eidolon.generation.world_generator import WorldGenerator


WIDTH = 80
HEIGHT = 60
SEED = 42


def get_food_signature(world) -> tuple:
    return tuple(
        (
            tile.flora.name if tile.flora is not None else None,
            round(tile.food, 8),
            round(tile.food_capacity, 8),
            round(tile.food_growth_rate, 8),
        )
        for row in world.tiles
        for tile in row
    )


def test_food_generation_creates_valid_food_state() -> None:
    world = WorldGenerator(SEED).generate_world(
        WIDTH,
        HEIGHT,
    )

    FoodGenerator(
        Random(SEED + 1)
    ).populate(world)

    food_tiles = 0

    for row in world.tiles:
        for tile in row:
            if tile.flora is None:
                assert tile.food == 0.0
                assert tile.food_capacity == 0.0
                assert tile.food_growth_rate == 0.0
                continue

            food_tiles += 1

            assert tile.food >= 0.0
            assert tile.food <= tile.food_capacity
            assert tile.food_capacity > 0.0
            assert tile.food_growth_rate > 0.0

    assert food_tiles >= 0


def test_food_generation_is_deterministic_for_same_seed() -> None:
    world_a = WorldGenerator(SEED).generate_world(
        WIDTH,
        HEIGHT,
    )

    world_b = WorldGenerator(SEED).generate_world(
        WIDTH,
        HEIGHT,
    )

    FoodGenerator(
        Random(SEED + 1)
    ).populate(world_a)

    FoodGenerator(
        Random(SEED + 1)
    ).populate(world_b)

    assert get_food_signature(world_a) == get_food_signature(world_b)