from eidolon.config import CONFIG
from eidolon.world.position import Position
from eidolon.world.world import World


class FoodSystem:
    """
    Handles runtime food changes inside the world.

    Responsibilities:
    - Regenerate food produced by existing flora.
    - Allow food to be consumed without ever becoming negative.

    This class does not decide:
    - Which flora exists.
    - Where flora is generated.
    - What an agent wants to eat.
    - How much an agent needs.
    """

    def grow(
        self,
        world: World,
        delta_time: float,
    ) -> None:

        if delta_time < 0:
            raise ValueError(
                "delta_time cannot be negative."
            )

        if delta_time == 0:
            return

        growth_multiplier = (
            CONFIG.vegetation
            .global_food_growth_multiplier
        )

        for row in world.tiles:
            for tile in row:

                if tile.flora is None:
                    continue

                if tile.food_capacity <= 0:
                    continue

                if tile.food_growth_rate <= 0:
                    continue

                food_growth = (
                    tile.food_growth_rate
                    * growth_multiplier
                    * delta_time
                )

                tile.food = min(
                    tile.food + food_growth,
                    tile.food_capacity,
                )

    def consume(
        self,
        world: World,
        position: Position,
        amount: float,
    ) -> float:

        if amount < 0:
            raise ValueError(
                "amount cannot be negative."
            )

        if amount == 0:
            return 0.0

        tile = world.get_tile(
            position
        )

        if tile.flora is None:
            return 0.0

        available_food = max(
            0.0,
            tile.food,
        )

        consumed = min(
            amount,
            available_food,
        )

        tile.food -= consumed

        if tile.food < 0:
            tile.food = 0.0

        return consumed