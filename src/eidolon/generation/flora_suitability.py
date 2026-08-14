from eidolon.generation.flora_rules import FloraRule, FLORA_RULES
from eidolon.world.tile import Tile


def _range_score(
    value: float,
    minimum: float,
    maximum: float,
) -> float:
    if value < minimum or value > maximum:
        return 0.0

    distance_to_minimum = value - minimum
    distance_to_maximum = maximum - value

    range_width = maximum - minimum

    if range_width <= 0:
        return 1.0

    distance_to_edge = min(
        distance_to_minimum,
        distance_to_maximum,
    )

    return min(
        1.0,
        (distance_to_edge / range_width) * 2,
    )


def get_flora_suitability(
    tile: Tile,
    rule: FloraRule,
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


def get_suitable_flora_rules(
    tile: Tile,
) -> list[FloraRule]:

    if tile.biome is None:
        return []

    rules = FLORA_RULES.get(
        tile.biome,
        [],
    )

    suitable_rules = []

    for rule in rules:

        suitability = get_flora_suitability(
            tile,
            rule,
        )

        if suitability > 0:
            suitable_rules.append(rule)

    return suitable_rules