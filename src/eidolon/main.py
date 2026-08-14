import random

import pygame

from eidolon.core.clock import SimulationClock
from eidolon.core.simulation import Simulation

from eidolon.generation.agent_generator import AgentGenerator
from eidolon.generation.decoration_generator import (
    DecorationGenerator,
)
from eidolon.generation.food_generator import FoodGenerator
from eidolon.generation.world_generator import WorldGenerator

from eidolon.rendering.pygame_renderer import PygameRenderer


WORLD_WIDTH = 30
WORLD_HEIGHT = 20

SEED = 102

AGENT_SPAWN_PROBABILITY = 0.02

FPS = 5


def main() -> None:

    # --------------------------------------------------
    # Generate world
    # --------------------------------------------------

    world_generator = WorldGenerator(
        seed=SEED
    )

    world = world_generator.generate_world(
        width=WORLD_WIDTH,
        height=WORLD_HEIGHT,
    )

    # --------------------------------------------------
    # Create independent random streams
    # --------------------------------------------------
    #
    # Keeping generation RNGs separate from the
    # simulation RNG means that changing generation
    # logic does not unexpectedly change agent behavior.
    #

    food_rng = random.Random(
        SEED + 1
    )

    decoration_rng = random.Random(
        SEED + 2
    )

    agent_rng = random.Random(
        SEED + 3
    )

    # --------------------------------------------------
    # Populate food-producing flora
    # --------------------------------------------------

    food_generator = FoodGenerator(
        rng=food_rng
    )

    food_generator.populate(
        world=world
    )

    # --------------------------------------------------
    # Populate environmental decorations
    # --------------------------------------------------

    decoration_generator = DecorationGenerator(
        rng=decoration_rng
    )

    decoration_generator.populate(
        world=world
    )

    # --------------------------------------------------
    # Generate agents
    # --------------------------------------------------

    agents = AgentGenerator(
        rng=agent_rng
    ).populate(
        world=world,
        agent_spawn_probability=AGENT_SPAWN_PROBABILITY,
    )

    # --------------------------------------------------
    # Create simulation
    # --------------------------------------------------

    simulation = Simulation(
        world=world,
        agents=agents,
        clock=SimulationClock(),
        seed=SEED,
    )

    # --------------------------------------------------
    # Create renderer
    # --------------------------------------------------

    renderer = PygameRenderer(
        world
    )

    # --------------------------------------------------
    # Pygame timing
    # --------------------------------------------------

    pygame_clock = pygame.time.Clock()

    # --------------------------------------------------
    # Main loop
    # --------------------------------------------------

    running = True

    while running:

        # Handle window events.
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

        # Advance the simulation.
        simulation.step()

        # Render the current simulation state.
        renderer.render(
            simulation
        )

        # Limit simulation/rendering speed.
        pygame_clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()