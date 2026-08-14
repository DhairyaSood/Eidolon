from random import Random

from eidolon.generation.decoration_rules import DECORATION_RULES
from eidolon.generation.decoration_selector import (
    select_decoration,
)
from eidolon.generation.decoration_suitability import (
    get_decoration_suitability,
)
from eidolon.world.biome import Biome
from eidolon.world.tile import Tile


def main() -> None:

    rng = Random(42)

    tile = Tile(
        biome=Biome.GRASS,
        temperature=0.65,
        moisture=0.60,
    )

    rules = DECORATION_RULES[Biome.GRASS]

    suitability_scores = {
        rule: get_decoration_suitability(
            tile,
            rule,
        )
        for rule in rules
    }

    selection_counts = {
        rule.decoration: 0
        for rule in rules
    }

    selections = 10_000

    for _ in range(selections):

        selected_rule = select_decoration(
            rules,
            suitability_scores,
            rng,
        )

        if selected_rule is not None:
            selection_counts[
                selected_rule.decoration
            ] += 1

    print("Grass decoration distribution:")

    for rule in rules:

        decoration = rule.decoration

        count = selection_counts[
            decoration
        ]

        percentage = (
            count / selections
        ) * 100

        suitability = suitability_scores[
            rule
        ]

        print(
            f"{decoration.name:20}"
            f" {count:5}"
            f" ({percentage:5.2f}%)"
            f" suitability={suitability:.3f}"
        )


if __name__ == "__main__":
    main()