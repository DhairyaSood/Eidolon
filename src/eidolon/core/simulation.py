from eidolon.world.world import World
from eidolon.agents.agent import Agent
from eidolon.core.clock import SimulationClock
from eidolon.world.position import Position
from eidolon.ai.perception import find_visible_food
from eidolon.ai.decision import choose_food_target
from eidolon.world.geometry import MOVEMENT_DIRECTIONS
import random

class Simulation:
    def __init__(
        self,
        world: World,
        agents: list[Agent],
        clock: SimulationClock,
        seed: int | None = None
    ):
        self.world = world
        self.agents = agents
        self.clock = clock
        self.random = random.Random(seed)
        
    def step(self):
        
        self.update_all_agents()
           
        # advance simulation time
        self.clock.advance()
        
    def update_all_agents(self):
        for agent in self.agents:
            self.update_agent(agent)
            
    def update_agent(self, agent: Agent):
        
        # skip dead agents
        if not agent.alive:
            return
        
        self.update_needs(agent)
        
        # perception
        visible_food = find_visible_food(
            world = self.world,
            agent = agent
        )
        
        # deicision
        target = choose_food_target(
            visible_food = visible_food,
            agent = agent
        )
        
        # action
        if target is not None:
            self.move_towards(
                agent = agent,
                target = target.position
            )
        else:
            self.wander(agent)
        
        # interaction
        self.eat(agent)
            
    def update_needs(self, agent: Agent):
        
        # update agent status
        agent.hunger += 0.25
        agent.energy -= 0.5
        agent.age += 1
        
        # check for death
        if agent.energy <= 0:
            agent.alive = False
            
    def eat(self, agent: Agent):
        
        # get the tile agent is on
        tile = self.world.get_tile(agent.position)
        
        # guard clause for food
        if tile.food <= 0:
            return
        
        # eat and update hunger, energy and food on tile
        food_eaten = min(1.0, tile.food)
            
        tile.food -= food_eaten
        agent.hunger = max(0.0, agent.hunger - food_eaten)
        agent.energy = min(100.0, agent.energy + food_eaten)
    
    def move(self, agent: Agent, dx: int, dy: int):
        
        # calculate new position coordinates
        new_x = agent.position.x + dx
        new_y = agent.position.y + dy
        
        # creating new position
        new_position = Position(new_x, new_y)
        
        # validating new position and only moving if
        # new position is inside the world boundary
        # and if there is no other agent there
        if not self.world.is_inside(new_position):
            return
        
        if self.is_occupied(new_position, agent):
            return
        
        agent.recent_positions.append(agent.position)
        agent.position = new_position
    
    def move_towards(self, agent: Agent, target: Position):
        dx = self.direction_to(agent.position.x, target.x)
        dy = self.direction_to(agent.position.y, target.y)
        self.move(agent, dx, dy)
    
    def direction_to(self, current: int, target: int) -> int:
        if current < target:
            return 1
        elif current > target:
            return -1
        else:
            return 0
    
    def get_valid_moves(self, agent: Agent) -> list[tuple[int, int]]:
        valid_moves = []
        
        # calculating next supposed position of agent
        for (dx,dy) in MOVEMENT_DIRECTIONS:
            
            next_position = Position(
                agent.position.x + dx,
                agent.position.y + dy
            )
            # check if new position meets conditions of world boundary
            # and recent positions
            if not self.world.is_inside(next_position):
                continue
            
            if next_position in agent.recent_positions:
                continue
            valid_moves.append((dx, dy))
            
        return valid_moves
    
    def wander(self, agent: Agent):
        
        valid_moves = self.get_valid_moves(agent)
        
        if not valid_moves:
            return
        
        # picking a random direction from the valid ones
        dx, dy = self.random.choice(valid_moves)
        
        self.move(agent, dx, dy)
    
    def is_occupied(self, position: Position, current_agent: Agent) -> bool:
        
        for agent in self.agents:
            
            if agent is current_agent:
                continue
            
            if not agent.alive:
                continue
            
            if agent.position == position:
                return True
            
        return False