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
        death_rng: random.Random | None = None,
    ):
        self.config = config or CONFIG
        self.rng = rng or random.Random()
        self.death_rng = death_rng or random.Random()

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

    def die(self, world: World) -> dict:
        """Compute flora death for the current tick.

        For each tile with flora, compute death probability:
            p = base_death_probability * (1 + unsuitability_multiplier * (1 - suitability))
        where suitability = get_flora_suitability(tile, rule) for the tile's current climate.

        On death, the tile loses flora and keeps a small food residue (10% of food,
        capped at 10% of capacity), becoming eligible for spreading.

        Draws one random number per tick in row-major order of flora tiles from the
        FLORA_DEATH stream. When disabled, returns immediately without consuming
        any random numbers.

        Returns a dict with event counts: {'flora_deaths': int}.
        """
        lifecycle = self.config.flora_lifecycle
        if not lifecycle.enabled:
            return {"flora_deaths": 0}

        base_prob = lifecycle.base_death_probability
        multiplier = lifecycle.unsuitability_multiplier

        total_deaths = 0
        for y in range(world.height):
            for x in range(world.width):
                tile = world.tiles[y][x]
                if tile.flora is None:
                    continue

                # Get the flora rule for this tile
                suitable_rules = get_suitable_flora_rules(tile)
                source_rule = None
                for rule in suitable_rules:
                    if rule.flora == tile.flora:
                        source_rule = rule
                        break

                if source_rule is None:
                    continue

                # Compute suitability for this tile's climate
                suitability = get_flora_suitability(tile, source_rule)

                # Death probability: higher when suitability is low
                if suitability <= 0.0:
                    death_prob = base_prob * (1.0 + multiplier * 1.0)
                else:
                    death_prob = base_prob * (1.0 + multiplier * (1.0 - suitability))

                # Probability check using FLORA_DEATH stream
                if self.death_rng.random() < death_prob:
                    # Die: lose flora, keep small residue of food
                    tile.flora = None
                    residue = min(tile.food * 0.1, tile.food_capacity * 0.1)
                    tile.food = residue
                    total_deaths += 1

        return {"flora_deaths": total_deaths}
