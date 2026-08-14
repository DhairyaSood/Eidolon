from collections import Counter
from random import Random

from eidolon.generation.food_generator import FoodGenerator
from eidolon.generation.world_generator import WorldGenerator


WIDTH = 200
HEIGHT = 200
SEED = 42


def main() -> None:

    world_generator = WorldGenerator(SEED)

    world = world_generator.generate_world(
        WIDTH,
        HEIGHT,
    )

    food_generator = FoodGenerator(
        Random(SEED),
    )

    food_generator.populate(world)

    flora_counts = Counter()

    food_values = []

    for row in world.tiles:
        for tile in row:

            if tile.flora is None:
                continue

            flora_counts[tile.flora] += 1

            food_values.append(tile.food)

            assert tile.food >= 0.0

            assert tile.food <= tile.food_capacity

            assert tile.food_capacity > 0.0

            assert tile.food_growth_rate > 0.0

    print("Flora distribution:")

    for flora, count in flora_counts.items():

        percentage = (
            count / (WIDTH * HEIGHT)
        ) * 100

        print(
            f"{flora.name:10} "
            f"{count:6} "
            f"({percentage:6.2f}%)"
        )

    print()

    if food_values:

        print("Food statistics:")

        print(
            f"Minimum: {min(food_values):.3f}"
        )

        print(
            f"Maximum: {max(food_values):.3f}"
        )

        print(
            f"Average: "
            f"{sum(food_values) / len(food_values):.3f}"
        )


if __name__ == "__main__":
    main()