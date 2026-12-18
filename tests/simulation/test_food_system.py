import pytest

from eidolon.config import EidolonConfig
from eidolon.core.food_system import FoodSystem
from eidolon.world.biome import Biome
from eidolon.world.flora import FloraType
from eidolon.world.position import Position
from eidolon.world.world import World


def make_food_world() -> tuple[World, Position]:
    world = World(3, 3)

    position = Position(1, 1)
    tile = world.get_tile(position)

    tile.biome = Biome.FOREST
    tile.flora = FloraType.TREE_1
    tile.food_capacity = 10.0
    tile.food_growth_rate = 0.5
    tile.food = 2.0

    return world, position


def test_food_growth_uses_delta_time_and_config_multiplier() -> None:
    world, position = make_food_world()
    config = EidolonConfig()
    config.vegetation.global_food_growth_multiplier = 2.0

    food_system = FoodSystem(config)
    food_system.grow(
        world,
        delta_time=2.0,
    )

    assert world.get_tile(position).food == pytest.approx(4.0)


def test_food_consumption_returns_actual_amount() -> None:
    world, position = make_food_world()

    food_system = FoodSystem()

    consumed = food_system.consume(
        world,
        position,
        amount=1.5,
    )

    assert consumed == pytest.approx(1.5)
    assert world.get_tile(position).food == pytest.approx(0.5)


def test_food_consumption_cannot_make_food_negative() -> None:
    world, position = make_food_world()

    food_system = FoodSystem()

    consumed = food_system.consume(
        world,
        position,
        amount=10.0,
    )

    assert consumed == pytest.approx(2.0)
    assert world.get_tile(position).food == pytest.approx(0.0)


def test_food_growth_is_capped_at_capacity() -> None:
    world, position = make_food_world()

    tile = world.get_tile(position)
    tile.food = 9.9

    FoodSystem().grow(
        world,
        delta_time=10.0,
    )

    assert tile.food == pytest.approx(
        tile.food_capacity
    )


def test_food_system_rejects_negative_inputs() -> None:
    world, position = make_food_world()
    food_system = FoodSystem()

    with pytest.raises(
        ValueError,
        match="delta_time",
    ):
        food_system.grow(
            world,
            delta_time=-1.0,
        )

    with pytest.raises(
        ValueError,
        match="amount",
    ):
        food_system.consume(
            world,
            position,
            amount=-1.0,
        )


def test_food_growth_can_use_isolated_configuration() -> None:
    world, position = make_food_world()

    config = EidolonConfig()
    config.vegetation.global_food_growth_multiplier = 2.0
    config.validate()

    FoodSystem(config=config).grow(
        world,
        delta_time=2.0,
    )

    assert world.get_tile(position).food == pytest.approx(4.0)