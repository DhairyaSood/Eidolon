from random import Random

from eidolon.generation.decoration_rules import DECORATION_RULES
from eidolon.generation.decoration_selector import select_decoration
from eidolon.generation.decoration_suitability import (
    get_decoration_suitability,
)
from eidolon.world.biome import Biome
from eidolon.world.tile import Tile


def test_decoration_selection_returns_rule_from_input() -> None:
    rng = Random(42)

    tile = Tile(
        biome=Biome.GRASS,
        temperature=0.65,
        moisture=0.60,
    )

    rules = DECORATION_RULES[Biome.GRASS]

    suitability_scores = {
        rule: get_decoration_suitability(tile, rule)
        for rule in rules
    }

    selections = [
        select_decoration(
            rules,
            suitability_scores,
            rng,
        )
        for _ in range(500)
    ]

    assert all(selection in rules for selection in selections)
    assert any(selection is not None for selection in selections)


def test_decoration_selection_returns_none_with_zero_scores() -> None:
    rng = Random(42)

    rules = DECORATION_RULES[Biome.GRASS]
    suitability_scores = {
        rule: 0.0
        for rule in rules
    }

    assert select_decoration(
        rules,
        suitability_scores,
        rng,
    ) is None