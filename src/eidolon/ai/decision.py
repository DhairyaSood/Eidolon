from eidolon.ai.perception import VisibleFood
from eidolon.agents.agent import Agent

# CONSTANTS

FOOD_WEIGHT = 1.0
TRAVEL_COST_WEIGHT = 0.5


def score_food_target(
    food: VisibleFood,
    agent: Agent
) -> float:
    
    # penalizing greater hunger
    hunger_factor = 1 + (agent.hunger/100)
    
    # calculate score
    score = (
        FOOD_WEIGHT * food.amount * hunger_factor - TRAVEL_COST_WEIGHT * food.distance
    )
    return score
    

def choose_food_target(
    visible_food: list[VisibleFood],
    agent: Agent
) -> VisibleFood | None:
    
    best_food = None
    best_score = float("-inf")
    
    for food in visible_food:
        score = score_food_target(food, agent)
        if score > best_score:
            best_score = score
            best_food = food
    return best_food