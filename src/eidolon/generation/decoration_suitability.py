from eidolon.generation.decoration_rules import (
    DECORATION_RULES,
    DecorationRule,
)
from eidolon.world.tile import Tile


def _range_score(
    value: float,
    minimum: float,
    maximum: float,
) -> float:
    if value < minimum or value > maximum:
        return 0.0

    range_width = maximum - minimum

    if range_width <= 0:
        return 1.0

    distance_to_edge = min(
        value - minimum,
        maximum - value,
    )

    return min(
        1.0,
        (distance_to_edge / range_width) * 2,
    )


def get_decoration_suitability(
    tile: Tile,
    rule: DecorationRule,
) -> float:
    temperature_score = _range_score(
        tile.temperature,
        rule.min_temperature,
        rule.max_temperature,
    )

    moisture_score = _range_score(
        tile.moisture,
        rule.min_moisture,
        rule.max_moisture,
    )

    return (
        temperature_score
        * moisture_score
    )


def get_suitable_decoration_rules(
    tile: Tile,
) -> list[DecorationRule]:

    if tile.biome is None:
        return []

    rules = DECORATION_RULES.get(
        tile.biome,
        [],
    )

    return [
        rule
        for rule in rules
        if get_decoration_suitability(
            tile,
            rule,
        ) > 0
    ]