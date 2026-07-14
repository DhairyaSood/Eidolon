from random import Random

from eidolon.world.position import Position
from eidolon.world.world import World


class FoodGenerator:
    def __init__(
        self,
        rng: Random,
    ):
        self.rng = rng

    def populate(
        self,
        world: World,
        food_spawn_probability: float,
        max_food_per_tile: float,
    ) -> None:

        if not (0 <= food_spawn_probability <= 1):
            raise ValueError(
                "food_spawn_probability must be between 0 and 1."
            )

        if max_food_per_tile < 1:
            raise ValueError(
                "max_food_per_tile must be at least 1."
            )

        for y in range(world.height):
            for x in range(world.width):

                if self.rng.random() >= food_spawn_probability:
                    continue

                position = Position(x, y)
                tile = world.get_tile(position)

                tile.food += self.rng.uniform(
                    1,
                    max_food_per_tile,
                )