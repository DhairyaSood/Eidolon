from eidolon.world.world import World
from eidolon.agents.agent import Agent
from eidolon.core.clock import SimulationClock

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
        for agent in self.agents:
            
            # skip dead agents
            if not agent.alive:
                continue
            
            # update agent status
            agent.hunger += 1
            agent.energy -= 0.5
            agent.age += 1
            
            # check for death
            if agent.energy <= 0:
                agent.alive = False
            
        # advance simulation time
        self.clock.advance()
        