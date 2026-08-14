from random import Random

from eidolon.generation.flora_rules import FLORA_RULES
from eidolon.generation.flora_selector import select_flora
from eidolon.generation.flora_suitability import (
    get_flora_suitability,
)
from eidolon.world.biome import Biome
from eidolon.world.tile import Tile


def main() -> None:

    rng = Random(42)

    rules = FLORA_RULES[Biome.FOREST]

    tile = Tile(
        biome=Biome.FOREST,
        temperature=0.70,
        moisture=0.80,
    )

    suitability_scores = {
        rule: get_flora_suitability(
            tile,
            rule,
        )
        for rule in rules
    }

    selection_counts = {
        rule.flora: 0
        for rule in rules
    }

    selections = 10_000

    for _ in range(selections):

        selected_rule = select_flora(
            rules,
            rng,
            suitability_scores,
        )

        if selected_rule is not None:
            selection_counts[selected_rule.flora] += 1

    print("Forest flora distribution:")

    for rule in rules:

        flora = rule.flora
        count = selection_counts[flora]
        suitability = suitability_scores[rule]

        percentage = (
            count / selections
        ) * 100

        print(
            f"{flora.name:10} "
            f"{count:5} "
            f"({percentage:5.2f}%) "
            f"suitability={suitability:.3f}"
        )


if __name__ == "__main__":
    main()