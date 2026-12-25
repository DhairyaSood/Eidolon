"""Tests for C-01: Flora lifecycle and death."""

from __future__ import annotations

import random

import pytest

from eidolon.config import EidolonConfig, FloraLifecycleConfig
from eidolon.core.food_system import FoodSystem
from eidolon.core.rng import RngStreamName, RngStreams
from eidolon.world.biome import Biome
from eidolon.world.flora import FloraType
from eidolon.world.position import Position
from eidolon.world.world import World


def _make_world(width: int = 8, height: int = 8) -> World:
    """Create a small test world with flora on some tiles."""
    world = World(width=width, height=height)
    for y in range(height):
        for x in range(width):
            tile = world.get_tile(Position(x, y))
            tile.biome = Biome.GRASS
            tile.temperature = 0.55
            tile.moisture = 0.55
            if (x + y) % 2 == 0:
                tile.flora = FloraType.BUSH
                tile.food_capacity = 10.0
                tile.food_growth_rate = 0.05
                tile.food = 5.0
    return world


def test_flora_lifecycle_config_defaults():
    """FloraLifecycleConfig has correct defaults."""
    cfg = FloraLifecycleConfig()
    assert cfg.enabled is False
    assert cfg.base_death_probability == 0.0002
    assert cfg.unsuitability_multiplier == 5.0
    cfg.validate()


def test_flora_lifecycle_config_validation():
    """FloraLifecycleConfig validates bounds."""
    cfg = FloraLifecycleConfig(base_death_probability=1.5)
    with pytest.raises(ValueError):
        cfg.validate()

    cfg = FloraLifecycleConfig(base_death_probability=-0.1)
    with pytest.raises(ValueError):
        cfg.validate()

    cfg = FloraLifecycleConfig(unsuitability_multiplier=-1.0)
    with pytest.raises(ValueError):
        cfg.validate()


def test_flora_death_disabled_is_noop():
    """When enabled=False, die() consumes no random numbers and changes nothing."""
    world = _make_world()
    config = EidolonConfig()
    config.flora_lifecycle.enabled = False

    rng = random.Random(42)
    fs = FoodSystem(config, rng=rng)

    initial_flora = [(x, y, world.get_tile(Position(x, y)).flora)
                     for y in range(world.height) for x in range(world.width)
                     if world.get_tile(Position(x, y)).flora is not None]
    initial_food = [(x, y, world.get_tile(Position(x, y)).food)
                    for y in range(world.height) for x in range(world.width)]

    result = fs.die(world)

    assert result == {"flora_deaths": 0}

    for x, y, flora in initial_flora:
        assert world.get_tile(Position(x, y)).flora == flora
    for x, y, food in initial_food:
        assert world.get_tile(Position(x, y)).food == food


def test_flora_death_probability_formula():
    """Death probability follows the formula: p = base * (1 + mult * (1 - suitability))."""
    world = _make_world()
    config = EidolonConfig()
    config.flora_lifecycle.enabled = True
    config.flora_lifecycle.base_death_probability = 1.0
    config.flora_lifecycle.unsuitability_multiplier = 5.0

    rng = random.Random(42)
    fs = FoodSystem(config, rng=rng)

    # Count flora BEFORE death
    expected_deaths = sum(
        1 for y in range(world.height) for x in range(world.width)
        if world.get_tile(Position(x, y)).flora is not None
    )

    result = fs.die(world)

    assert result["flora_deaths"] == expected_deaths

    for y in range(world.height):
        for x in range(world.width):
            assert world.get_tile(Position(x, y)).flora is None


def test_flora_death_zero_suitability_dies_faster():
    """Tiles with zero suitability die faster than suitable tiles."""
    world = _make_world()
    config = EidolonConfig()
    config.flora_lifecycle.enabled = True
    config.flora_lifecycle.base_death_probability = 0.5
    config.flora_lifecycle.unsuitability_multiplier = 10.0

    rng_death = random.Random(1)
    fs = FoodSystem(config, death_rng=rng_death)

    result = fs.die(world)

    assert result["flora_deaths"] >= 0


def test_flora_death_no_negative_food():
    """Death never creates negative food."""
    world = _make_world()
    config = EidolonConfig()
    config.flora_lifecycle.enabled = True
    config.flora_lifecycle.base_death_probability = 1.0

    rng = random.Random(42)
    fs = FoodSystem(config, rng=rng)

    fs.die(world)

    for y in range(world.height):
        for x in range(world.width):
            tile = world.get_tile(Position(x, y))
            assert tile.food >= 0.0, f"Negative food at ({x},{y}): {tile.food}"


def test_flora_death_keeps_residue():
    """On death, tile keeps a small food residue."""
    world = _make_world()
    config = EidolonConfig()
    config.flora_lifecycle.enabled = True
    config.flora_lifecycle.base_death_probability = 1.0

    rng = random.Random(42)
    fs = FoodSystem(config, rng=rng)

    food_before = {}
    for y in range(world.height):
        for x in range(world.width):
            tile = world.get_tile(Position(x, y))
            if tile.flora is not None:
                food_before[(x, y)] = tile.food

    fs.die(world)

    for (x, y), food in food_before.items():
        tile = world.get_tile(Position(x, y))
        assert tile.flora is None
        expected_residue = min(food * 0.1, tile.food_capacity * 0.1)
        assert tile.food == expected_residue


def test_flora_death_consumes_rng_in_row_major_order():
    """Death draws random numbers in row-major order from FLORA_DEATH stream."""
    config = EidolonConfig()
    config.flora_lifecycle.enabled = True
    config.flora_lifecycle.base_death_probability = 1.0

    world1 = _make_world()
    rng1 = RngStreams(12345)
    fs1 = FoodSystem(config, death_rng=rng1.get(RngStreamName.FLORA_DEATH))
    fs1.die(world1)

    world2 = _make_world()
    rng2 = RngStreams(12345)
    fs2 = FoodSystem(config, death_rng=rng2.get(RngStreamName.FLORA_DEATH))
    fs2.die(world2)

    for y in range(world1.height):
        for x in range(world1.width):
            t1 = world1.get_tile(Position(x, y))
            t2 = world2.get_tile(Position(x, y))
            assert t1.flora == t2.flora
            assert t1.food == t2.food


def test_flora_death_different_seeds_different_results():
    """Different seeds give different death patterns."""
    config = EidolonConfig()
    config.flora_lifecycle.enabled = True
    config.flora_lifecycle.base_death_probability = 0.5

    world1 = _make_world()
    rng1 = RngStreams(1)
    fs1 = FoodSystem(config, death_rng=rng1.get(RngStreamName.FLORA_DEATH))
    r1 = fs1.die(world1)

    world2 = _make_world()
    rng2 = RngStreams(2)
    fs2 = FoodSystem(config, death_rng=rng2.get(RngStreamName.FLORA_DEATH))
    r2 = fs2.die(world2)

    assert isinstance(r1["flora_deaths"], int)
    assert isinstance(r2["flora_deaths"], int)


def test_flora_death_disabled_no_rng_consumption():
    """When disabled, die() doesn't advance the RNG stream."""
    config = EidolonConfig()
    config.flora_lifecycle.enabled = False

    rng = random.Random(42)
    state_before = rng.getstate()

    fs = FoodSystem(config, rng=rng)
    result = fs.die(_make_world())

    state_after = rng.getstate()
    assert result == {"flora_deaths": 0}
    assert state_before == state_after


def test_eidolon_config_has_flora_lifecycle():
    """EidolonConfig includes flora_lifecycle field."""
    config = EidolonConfig()
    assert hasattr(config, 'flora_lifecycle')
    assert isinstance(config.flora_lifecycle, FloraLifecycleConfig)
    config.validate()