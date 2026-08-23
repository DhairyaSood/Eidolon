from eidolon.generation.flora_rules import FLORA_RULES
from eidolon.generation.flora_suitability import (
    get_flora_suitability,
    get_suitable_flora_rules,
)
from eidolon.world.biome import Biome
from eidolon.world.tile import Tile


def test_water_has_no_suitable_flora() -> None:
    tile = Tile(
        biome=Biome.WATER,
        temperature=0.70,
        moisture=0.80,
    )

    assert get_suitable_flora_rules(tile) == []


def test_forest_tile_has_suitable_flora() -> None:
    tile = Tile(
        biome=Biome.FOREST,
        temperature=0.70,
        moisture=0.80,
    )

    rules = get_suitable_flora_rules(tile)

    assert rules
    assert all(
        get_flora_suitability(tile, rule) > 0.0
        for rule in rules
    )


def test_ineligible_conditions_have_zero_suitability() -> None:
    rule = FLORA_RULES[Biome.FOREST][0]

    too_cold = Tile(
        biome=Biome.FOREST,
        temperature=0.0,
        moisture=0.80,
    )

    too_dry = Tile(
        biome=Biome.FOREST,
        temperature=0.70,
        moisture=0.0,
    )

    assert get_flora_suitability(
        too_cold,
        rule,
    ) == 0.0

    assert get_flora_suitability(
        too_dry,
        rule,
    ) == 0.0