from random import Random

from eidolon.generation.flora_rules import FLORA_RULES
from eidolon.generation.flora_selector import select_flora
from eidolon.generation.flora_suitability import get_flora_suitability
from eidolon.world.biome import Biome
from eidolon.world.tile import Tile


def test_flora_selection_returns_rule_from_input() -> None:
    rng = Random(42)

    rules = FLORA_RULES[Biome.FOREST]

    tile = Tile(
        biome=Biome.FOREST,
        temperature=0.70,
        moisture=0.80,
    )

    suitability_scores = {
        rule: get_flora_suitability(tile, rule)
        for rule in rules
    }

    selections = [
        select_flora(
            rules,
            rng,
            suitability_scores,
        )
        for _ in range(500)
    ]

    assert all(selection in rules for selection in selections)
    assert any(selection is not None for selection in selections)


def test_flora_selection_returns_none_with_zero_scores() -> None:
    rng = Random(42)

    rules = FLORA_RULES[Biome.FOREST]
    suitability_scores = {
        rule: 0.0
        for rule in rules
    }

    assert select_flora(
        rules,
        rng,
        suitability_scores,
    ) is None