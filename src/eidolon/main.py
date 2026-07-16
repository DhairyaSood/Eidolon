import pygame

from eidolon.world.world import World

from eidolon.core.clock import SimulationClock
from eidolon.core.simulation import Simulation

from eidolon.generation.food_generator import FoodGenerator
from eidolon.generation.agent_generator import AgentGenerator

from eidolon.rendering.pygame_renderer import PygameRenderer


def main():

    # ----------------------------------
    # Create world
    # ----------------------------------

    world = World(
        width=30,
        height=20,
    )

    # ----------------------------------
    # Create simulation
    # ----------------------------------

    simulation = Simulation(
        world=world,
        agents=[],
        clock=SimulationClock(),
        seed=102,
    )

    # ----------------------------------
    # Populate world
    # ----------------------------------

    FoodGenerator(
        simulation.random,
    ).populate(
        world=world,
        food_spawn_probability=0.08,
        max_food_per_tile=10,
    )

    simulation.agents.extend(
        AgentGenerator(
            simulation.random,
        ).populate(
            world=world,
            agent_spawn_probability=0.02,
        )
    )
    
    # creating a clock
    clock = pygame.time.Clock()

    # ----------------------------------
    # Create renderer
    # ----------------------------------

    renderer = PygameRenderer(world)

    # ----------------------------------
    # Main loop
    # ----------------------------------

    running = True

    while running:

        # Handle window events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
        simulation.step()
        
        # Draw one frame
        renderer.render(simulation)
        
        clock.tick(5)

    pygame.quit()


if __name__ == "__main__":
    main()