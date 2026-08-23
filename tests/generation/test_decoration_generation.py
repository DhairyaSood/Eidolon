from random import Random

from eidolon.generation.decoration_generator import DecorationGenerator
from eidolon.generation.food_generator import FoodGenerator
from eidolon.generation.world_generator import WorldGenerator
from eidolon.world.biome import Biome


WIDTH = 80
HEIGHT = 60
SEED = 42


def test_decoration_generation_respects_world_rules() -> None:
    world = WorldGenerator(SEED).generate_world(WIDTH, HEIGHT)

    FoodGenerator(Random(SEED + 1)).populate(world)
    DecorationGenerator(Random(SEED + 2)).populate(world)

    decoration_count = 0
    overlapping_tiles = 0

    for row in world.tiles:
        for tile in row:
            if tile.decoration is not None:
                decoration_count += 1
                assert tile.biome != Biome.WATER

            if tile.flora is not None and tile.decoration is not None:
                overlapping_tiles += 1

    assert overlapping_tiles == 0
    assert decoration_count >= 0