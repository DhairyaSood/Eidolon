from eidolon.agents.agent import Agent
from eidolon.ai.perception import VisibleFood
from eidolon.config import CONFIG


def score_food_target(
    food: VisibleFood,
    agent: Agent,
) -> float:

    hunger_factor = (
        1.0
        + (
            agent.hunger
            / CONFIG.needs.maximum_hunger
        )
    )

    return (
        CONFIG.ai.food_weight
        * food.amount
        * hunger_factor
        - CONFIG.ai.travel_cost_weight
        * food.distance
    )


def choose_food_target(
    visible_food: list[VisibleFood],
    agent: Agent,
) -> VisibleFood | None:

    best_food = None
    best_score = float("-inf")

    for food in visible_food:

        score = score_food_target(
            food,
            agent,
        )

        if score > best_score:
            best_score = score
            best_food = food

    return best_food