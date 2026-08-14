from random import Random

from eidolon.generation.flora_rules import FloraRule


def select_flora(
    rules: list[FloraRule],
    rng: Random,
    suitability_scores: dict[FloraRule, float],
) -> FloraRule | None:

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