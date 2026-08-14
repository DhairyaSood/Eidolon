from random import Random

from eidolon.generation.decoration_rules import DecorationRule


def select_decoration(
    rules: list[DecorationRule],
    suitability_scores: dict[DecorationRule, float],
    rng: Random,
) -> DecorationRule | None:

    if not rules:
        return None

    total_weight = sum(
        rule.weight
        * rule.density
        * suitability_scores[rule]
        for rule in rules
    )

    if total_weight <= 0:
        return None

    roll = rng.uniform(
        0,
        total_weight,
    )

    for rule in rules:

        effective_weight = (
            rule.weight
            * rule.density
            * suitability_scores[rule]
        )

        roll -= effective_weight

        if roll <= 0:
            return rule

    return rules[-1]