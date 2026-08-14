from random import Random

from eidolon.generation.decoration_selector import (
    select_decoration,
)
from eidolon.generation.decoration_suitability import (
    get_decoration_suitability,
    get_suitable_decoration_rules,
)
from eidolon.world.world import World


class DecorationGenerator:

    def __init__(
        self,
        rng: Random,
    ):
        self.rng = rng

    def populate(
        self,
        world: World,
    ) -> None:

        for y in range(world.height):
            for x in range(world.width):

                tile = world.tiles[y][x]

                # A food-producing flora already occupies
                # the tile visually, so don't place a
                # decoration on top of it for now.
                if tile.flora is not None:
                    continue

                suitable_rules = (
                    get_suitable_decoration_rules(
                        tile
                    )
                )

                if not suitable_rules:
                    continue

                suitability_scores = {
                    rule: get_decoration_suitability(
                        tile,
                        rule,
                    )
                    for rule in suitable_rules
                }

                selected_rule = select_decoration(
                    suitable_rules,
                    suitability_scores,
                    self.rng,
                )

                if selected_rule is None:
                    continue

                tile.decoration = (
                    selected_rule.decoration
                )