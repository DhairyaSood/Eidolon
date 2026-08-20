from random import Random

from eidolon.config import CONFIG
from eidolon.generation.flora_selector import select_flora
from eidolon.generation.flora_suitability import (
    get_flora_suitability,
    get_suitable_flora_rules,
)
from eidolon.generation.initial_food import (
    calculate_initial_food,
)
from eidolon.generation.vegetation_density import (
    calculate_vegetation_density,
)
from eidolon.world.world import World


class FoodGenerator:

    def __init__(
        self,
        rng: Random,
    ):
        self.rng = rng

    def populate(
        self,
        world: World,
    ) -> None:

        initial_food_multiplier = (
            CONFIG.vegetation
            .global_initial_food_multiplier
        )

        for y in range(world.height):
            for x in range(world.width):

                tile = world.tiles[y][x]

                vegetation_density = (
                    calculate_vegetation_density(
                        tile
                    )
                )

                if (
                    self.rng.random()
                    >= vegetation_density
                ):
                    continue

                suitable_rules = (
                    get_suitable_flora_rules(
                        tile
                    )
                )

                suitability_scores = {
                    rule: get_flora_suitability(
                        tile,
                        rule,
                    )
                    for rule in suitable_rules
                }

                selected_rule = select_flora(
                    suitable_rules,
                    self.rng,
                    suitability_scores,
                )

                if selected_rule is None:
                    continue

                tile.flora = selected_rule.flora

                tile.food_capacity = (
                    selected_rule.food_capacity
                )

                tile.food_growth_rate = (
                    selected_rule.food_growth_rate
                )

                base_initial_food = (
                    calculate_initial_food(
                        food_capacity=(
                            selected_rule.food_capacity
                        ),
                        initial_fill_min=(
                            selected_rule.initial_fill_min
                        ),
                        initial_fill_max=(
                            selected_rule.initial_fill_max
                        ),
                        rng=self.rng,
                    )
                )

                tile.food = min(
                    tile.food_capacity,
                    base_initial_food
                    * initial_food_multiplier,
                )