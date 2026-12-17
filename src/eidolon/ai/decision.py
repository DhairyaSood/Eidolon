from __future__ import annotations

from eidolon.agents.agent import Agent
from eidolon.ai.perception import VisibleFood
from eidolon.config import CONFIG, EidolonConfig


def score_food_target(
    food: VisibleFood,
    agent: Agent,
    config: EidolonConfig | None = None,
) -> float:
    """Score one visible food target for the agent."""

    active_config = config or agent.config or CONFIG

    hunger_factor = (
        1.0
        + agent.hunger / active_config.needs.maximum_hunger
    )

    return (
        active_config.ai.food_weight
        * food.amount
        * hunger_factor
        - active_config.ai.travel_cost_weight
        * food.distance
    )


def choose_food_target(
    visible_food: list[VisibleFood],
    agent: Agent,
    config: EidolonConfig | None = None,
) -> VisibleFood | None:
    """Choose the highest-scoring visible food target."""

    best_food: VisibleFood | None = None
    best_score = float("-inf")

    for food in visible_food:
        score = score_food_target(
            food,
            agent,
            config=config,
        )

        if score > best_score:
            best_score = score
            best_food = food

    return best_food