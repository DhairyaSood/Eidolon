from eidolon.core.food_system import FoodSystem
from eidolon.world.biome import Biome
from eidolon.world.flora import FloraType
from eidolon.world.position import Position
from eidolon.world.world import World


def main() -> None:
    world = World(3, 3)

    position = Position(1, 1)

    tile = world.get_tile(position)

    tile.biome = Biome.FOREST
    tile.flora = FloraType.TREE_1
    tile.food_capacity = 10.0
    tile.food_growth_rate = 0.5
    tile.food = 2.0

    food_system = FoodSystem()

    print("Initial food:", tile.food)

    # 2.0 + (0.5 * 2.0) = 3.0
    food_system.grow(
        world,
        delta_time=2.0,
    )

    print("After 2 seconds:", tile.food)

    # Request 1.5, so exactly 1.5 should be consumed.
    consumed = food_system.consume(
        world,
        position,
        amount=1.5,
    )

    print("Consumed:", consumed)
    print("Remaining food:", tile.food)

    # Request more than is available.
    consumed = food_system.consume(
        world,
        position,
        amount=10.0,
    )

    print("Consumed from over-request:", consumed)
    print("Remaining food:", tile.food)

    # Growing from zero should still work.
    food_system.grow(
        world,
        delta_time=2.0,
    )

    print("After regrowth:", tile.food)

    # Verify capacity is never exceeded.
    tile.food = 9.9

    food_system.grow(
        world,
        delta_time=10.0,
    )

    print("After large growth:", tile.food)

    assert tile.food == tile.food_capacity


if __name__ == "__main__":
    main()