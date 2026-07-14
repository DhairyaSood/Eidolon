from dataclasses import dataclass
from eidolon.world.world import World
from eidolon.agents.agent import Agent
from eidolon.world.geometry import chebyshev_distance
from eidolon.world.position import Position

@dataclass(frozen=True)
class VisibleFood:
    position: Position
    amount: float
    distance: int
    

def find_visible_food(
    world: World,
    agent: Agent
) -> list[VisibleFood]:
    
    visible_food = []
    
    # calculating start and end for search
    start_x = agent.position.x - agent.vision_radius
    end_x = agent.position.x + agent.vision_radius
    start_y = agent.position.y - agent.vision_radius
    end_y = agent.position.y + agent.vision_radius
    
    for y in range(start_y, end_y + 1):
        for x in range(start_x, end_x + 1):
            
            # creating position object
            position = Position(x=x, y=y)
            
            # exit the loop if position is not in world boundary
            if not world.is_inside(position):
                continue
            
            # find if the position has food
            tile = world.get_tile(position)
            if tile.food > 0:
                
                # add the info to custom class
                visible_food.append(
                    VisibleFood(
                        position = position,
                        amount = tile.food,
                        distance = chebyshev_distance(agent.position, position)
                    )
                )
    
    return visible_food