from __future__ import annotations

from eidolon.config import CONFIG, EidolonConfig
from eidolon.world.position import Position
from eidolon.world.world import World


class FoodSystem:
    """Handles runtime food growth and consumption."""

    def __init__(self, config: EidolonConfig | None = None):
        self.config = config or CONFIG

    def grow(self, world: World, delta_time: float) -> None:
        if delta_time < 0:
            raise ValueError("delta_time cannot be negative.")
        if delta_time == 0:
            return

        growth_multiplier = (
            self.config.vegetation.global_food_growth_multiplier
        )
        for row in world.tiles:
            for tile in row:
                if tile.flora is None:
                    continue
                growth = (
                    tile.food_growth_rate
                    * delta_time
                    * growth_multiplier
                )
                tile.food = min(
                    tile.food_capacity,
                    tile.food + growth,
                )

    def consume(self, world: World, position: Position, amount: float) -> float:
        if amount < 0:
            raise ValueError("amount cannot be negative.")
        if amount == 0:
            return 0.0

        tile = world.get_tile(position)
        consumed = min(tile.food, amount)
        tile.food -= consumed
        return consumed
