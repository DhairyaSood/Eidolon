from eidolon.world.world import World
from eidolon.world.position import Position
from eidolon.agents.agent import Agent
from eidolon.core.clock import SimulationClock
from eidolon.core.simulation import Simulation

world = World(20, 20)

agents = [
    Agent(
        id=1,
        position=Position(10, 10),
    )
]

clock = SimulationClock()

simulation = Simulation(
    world=world,
    agents=agents,
    clock=clock,
)

for _ in range(5):
    simulation.step()

    agent = agents[0]

    print(
        f"Tick={clock.tick} | "
        f"Energy={agent.energy} | "
        f"Hunger={agent.hunger} | "
        f"Age={agent.age} | "
        f"Alive={agent.alive}"
    )