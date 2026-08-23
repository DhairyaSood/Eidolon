from eidolon.generation.decoration_rules import DECORATION_RULES
from eidolon.generation.decoration_suitability import (
    get_decoration_suitability,
    get_suitable_decoration_rules,
)
from eidolon.world.biome import Biome
from eidolon.world.tile import Tile


def test_water_has_no_suitable_decorations() -> None:
    tile = Tile(
        biome=Biome.WATER,
        temperature=0.60,
        moisture=0.80,
    )

    assert get_suitable_decoration_rules(tile) == []


def test_grass_tile_has_suitable_rules() -> None:
    tile = Tile(
        biome=Biome.GRASS,
        temperature=0.65,
        moisture=0.60,
    )

    rules = get_suitable_decoration_rules(tile)

    assert rules
    assert all(
        get_decoration_suitability(tile, rule) > 0.0
        for rule in rules
    )


def test_ineligible_conditions_have_zero_suitability() -> None:
    rule = DECORATION_RULES[Biome.GRASS][0]

    too_cold = Tile(
        biome=Biome.GRASS,
        temperature=0.0,
        moisture=0.60,
    )

    too_dry = Tile(
        biome=Biome.GRASS,
        temperature=0.65,
        moisture=0.0,
    )

    assert get_decoration_suitability(
        too_cold,
        rule,
    ) == 0.0

    assert get_decoration_suitability(
        too_dry,
        rule,
    ) == 0.0