from __future__ import annotations

from dataclasses import dataclass

from eidolon.agents.agent import Agent
from eidolon.world.geometry import chebyshev_distance
from eidolon.world.position import Position
from eidolon.world.world import World


@dataclass(frozen=True, slots=True)
class VisibleFood:
    """A food resource currently visible to an agent."""

    position: Position
    amount: float
    distance: int


def find_visible_food(
    world: World,
    agent: Agent,
) -> list[VisibleFood]:
    """Return all food currently visible to an agent.

    Vision capability comes from the agent's phenotype. Perception
    only observes the world; it does not choose an action.
    """

    vision_radius = agent.phenotype.vision_radius

    start_x = agent.position.x - vision_radius
    end_x = agent.position.x + vision_radius
    start_y = agent.position.y - vision_radius
    end_y = agent.position.y + vision_radius

    visible_food: list[VisibleFood] = []

    for y in range(start_y, end_y + 1):
        for x in range(start_x, end_x + 1):
            position = Position(x=x, y=y)

            if not world.is_inside(position):
                continue

            tile = world.get_tile(position)

            if tile.food <= 0:
                continue

            visible_food.append(
                VisibleFood(
                    position=position,
                    amount=tile.food,
                    distance=chebyshev_distance(
                        agent.position,
                        position,
                    ),
                )
            )

    return visible_food