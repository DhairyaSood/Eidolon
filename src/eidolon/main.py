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

SEED = 1078

AGENT_SPAWN_PROBABILITY = 0.05

# Rendering remains smooth at 60 FPS.
RENDER_FPS = 60

# 1× should feel deliberately slow and observable.
# Higher multipliers scale simulation time, not rendering speed.
BASE_SIMULATION_TICKS_PER_SECOND = 5.0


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
        world=world,
        seed=SEED,
    )

    # --------------------------------------------------
    # Pygame timing
    # --------------------------------------------------

    pygame_clock = pygame.time.Clock()

    # Fractional simulation-step accumulator.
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

            # Convert the selected UI speed into
            # simulation ticks per second.
            ticks_per_second = (
                BASE_SIMULATION_TICKS_PER_SECOND
                * renderer.steps_per_frame()
            )

            # One render frame corresponds to 1/60 second.
            simulation_accumulator += (
                ticks_per_second
                / RENDER_FPS
            )

            # Consume all complete simulation ticks.
            while simulation_accumulator >= 1.0:

                simulation.step()

                simulation_accumulator -= 1.0

        # --------------------------------------------------
        # Manual single-step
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

        # --------------------------------------------------
        # Keep rendering smooth
        # --------------------------------------------------

        pygame_clock.tick(
            RENDER_FPS
        )

    renderer.shutdown()


if __name__ == "__main__":
    main()