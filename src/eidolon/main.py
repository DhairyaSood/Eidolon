import random

import pygame

from eidolon.config import CONFIG
from eidolon.core.clock import SimulationClock
from eidolon.core.simulation import Simulation

from eidolon.generation.agent_generator import AgentGenerator
from eidolon.generation.decoration_generator import (
    DecorationGenerator,
)
from eidolon.generation.food_generator import FoodGenerator
from eidolon.generation.world_generator import WorldGenerator

from eidolon.rendering.pygame_renderer import PygameRenderer


def main() -> None:
    CONFIG.validate()

    # --------------------------------------------------
    # Generate world
    # --------------------------------------------------

    world_generator = WorldGenerator(
        seed=CONFIG.run.seed
    )

    world = world_generator.generate_world()

    # --------------------------------------------------
    # Independent deterministic random streams
    # --------------------------------------------------

    food_rng = random.Random(
        CONFIG.run.seed + 1
    )

    decoration_rng = random.Random(
        CONFIG.run.seed + 2
    )

    agent_rng = random.Random(
        CONFIG.run.seed + 3
    )

    # --------------------------------------------------
    # Populate food-producing flora
    # --------------------------------------------------

    FoodGenerator(
        rng=food_rng
    ).populate(
        world=world
    )

    # --------------------------------------------------
    # Populate environmental decorations
    # --------------------------------------------------

    DecorationGenerator(
        rng=decoration_rng
    ).populate(
        world=world
    )

    # --------------------------------------------------
    # Generate agents
    # --------------------------------------------------

    agents = AgentGenerator(
        rng=agent_rng
    ).populate(
        world=world
    )

    # --------------------------------------------------
    # Create simulation
    # --------------------------------------------------

    simulation = Simulation(
        world=world,
        agents=agents,
        clock=SimulationClock(),
        seed=CONFIG.run.seed,
    )

    # --------------------------------------------------
    # Create renderer
    # --------------------------------------------------

    renderer = PygameRenderer(
        world=world,
        seed=CONFIG.run.seed,
    )

    pygame_clock = pygame.time.Clock()

    simulation_accumulator = 0.0

    running = True

    while running:

        # --------------------------------------------------
        # Handle events
        # --------------------------------------------------

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            else:
                renderer.handle_event(
                    event
                )

        # --------------------------------------------------
        # Advance simulation
        # --------------------------------------------------

        if renderer.should_step():

            ticks_per_second = (
                CONFIG.run
                .base_simulation_ticks_per_second
                * renderer.steps_per_frame()
            )

            simulation_accumulator += (
                ticks_per_second
                / CONFIG.run.render_fps
            )

            while simulation_accumulator >= 1.0:

                simulation.step()

                simulation_accumulator -= 1.0

        # --------------------------------------------------
        # Manual single step
        # --------------------------------------------------

        for _ in range(
            renderer.consume_pending_steps()
        ):
            simulation.step()

        # --------------------------------------------------
        # Render
        # --------------------------------------------------

        renderer.render(
            simulation
        )

        pygame_clock.tick(
            CONFIG.run.render_fps
        )

    renderer.shutdown()


if __name__ == "__main__":
    main()