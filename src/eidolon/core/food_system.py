from __future__ import annotations

import random

from eidolon.config import CONFIG, EidolonConfig
from eidolon.generation.flora_selector import select_flora
from eidolon.generation.flora_suitability import (
    get_flora_suitability,
    get_suitable_flora_rules,
)
from eidolon.world.position import Position
from eidolon.world.world import World


class FoodSystem:
    """Handles runtime food growth, consumption, and flora spreading."""

    def __init__(
        self,
        config: EidolonConfig | None = None,
        rng: random.Random | None = None,
    ):
        self.config = config or CONFIG
        self.rng = rng or random.Random()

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

    def spread(self, world: World) -> None:
        """Attempt to spread flora to adjacent suitable tiles."""
        spread_probability = self.config.vegetation.flora_spread_probability
        if spread_probability <= 0.0:
            return

        # Directions for 8-connected neighbors
        directions = [
            (-1, -1), (0, -1), (1, -1),
            (-1, 0),           (1, 0),
            (-1, 1),  (0, 1),  (1, 1),
        ]

        # Collect all source tiles with flora to avoid newly spread flora
        # spreading in the same tick
        sources: list[tuple[int, int]] = []
        for y in range(world.height):
            for x in range(world.width):
                tile = world.tiles[y][x]
                if tile.flora is not None:
                    sources.append((x, y))

        for x, y in sources:
            source_tile = world.tiles[y][x]
            source_flora = source_tile.flora
            if source_flora is None:
                continue

            # Find the flora rule for the source flora in this biome
            suitable_rules = get_suitable_flora_rules(source_tile)
            source_rule = None
            for rule in suitable_rules:
                if rule.flora == source_flora:
                    source_rule = rule
                    break

            if source_rule is None:
                continue

            # Try to spread to each neighbor
            for dx, dy in directions:
                nx, ny = x + dx, y + dy

                if not world.is_inside(Position(nx, ny)):
                    continue

                target_tile = world.tiles[ny][nx]

                # Skip if target already has flora or decoration
                if target_tile.flora is not None or target_tile.decoration is not None:
                    continue

                # Skip water biome
                if target_tile.biome is not None and target_tile.biome.name == "WATER":
                    continue

                # Check if the source flora is suitable for the target tile
                suitability = get_flora_suitability(target_tile, source_rule)
                if suitability <= 0.0:
                    continue

                # Probability check
                if self.rng.random() >= spread_probability:
                    continue

                # Spread successful - copy flora properties
                target_tile.flora = source_flora
                target_tile.food_capacity = source_rule.food_capacity
                target_tile.food_growth_rate = source_rule.food_growth_rate
                # Start with a small initial food amount
                initial_fill = (
                    source_rule.initial_fill_min
                    + self.rng.random()
                    * (source_rule.initial_fill_max - source_rule.initial_fill_min)
                )
                target_tile.food = min(
                    target_tile.food_capacity,
                    target_tile.food_capacity * initial_fill,
                )
