from eidolon.world.world import World
from eidolon.agents.agent import Agent
from eidolon.core.clock import SimulationClock
from eidolon.world.position import Position

class Simulation:
    def __init__(
        self,
        world: World,
        agents: list[Agent],
        clock: SimulationClock
    ):
        self.world = world
        self.agents = agents
        self.clock = clock
        
    def step(self):
        
        self.update_all_agents()
           
        # advance simulation time
        self.clock.advance()
        
    def update_all_agents(self):
        for agent in self.agents:
            self.update_agent(agent)
            
    def update_agent(self, agent: Agent):
        
        self.update_needs(agent)
        self.eat(agent)
            
    def update_needs(self, agent: Agent):
        
        # skip dead agents
        if not agent.alive:
            return
        
        # update agent status
        agent.hunger += 1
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
        agent.energy += food_eaten
    
    def move(self, agent: Agent, dx: int, dy: int):
        
        # calculate new position coordinates
        new_x = agent.position.x + dx
        new_y = agent.position.y + dy
        
        # creating new position
        new_position = Position(new_x, new_y)
        
        # validating new position and only moving if
        # new position is inside the world boundary
        if self.world.is_inside(new_position):
            agent.position = new_position
        