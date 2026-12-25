"""Eidolon Field Observatory - Interactive world simulation viewer."""

import argparse
import random
from collections import deque

import pygame

from eidolon.config import CONFIG, EidolonConfig
from eidolon.core.clock import SimulationClock
from eidolon.core.rng import RngStreams, RngStreamName
from eidolon.core.simulation import Simulation
from eidolon.experiments.checkpoint import Checkpoint
from eidolon.experiments.scenario import config_fingerprint
from eidolon.generation.agent_generator import AgentGenerator
from eidolon.generation.decoration_generator import DecorationGenerator
from eidolon.generation.food_generator import FoodGenerator
from eidolon.generation.world_generator import WorldGenerator
from eidolon.rendering.pygame_renderer import PygameRenderer


TIMELINE_WINDOW_TICKS = 400
TIMELINE_CHECKPOINT_INTERVAL = 100
TIMELINE_CHECKPOINT_COUNT = 6


def _capture_timeline_checkpoint(
    simulation: Simulation,
) -> Checkpoint:
    """Capture the current simulation state as a timeline checkpoint."""
    return Checkpoint.capture(
        simulation,
        scenario_id="interactive",
        config_fingerprint=config_fingerprint(simulation.config),
    )


def _restore_timeline(
    checkpoints: deque[Checkpoint],
    target_tick: int,
    config: EidolonConfig,
) -> Simulation:
    """Restore the closest available checkpoint and replay to target_tick."""
    eligible = [
        checkpoint
        for checkpoint in checkpoints
        if checkpoint.tick <= target_tick
    ]

    if not eligible:
        raise ValueError(
            f"No timeline checkpoint is available before tick {target_tick}."
        )

    simulation = max(
        eligible,
        key=lambda checkpoint: checkpoint.tick,
    ).restore(config)
    for _ in range(target_tick - simulation.clock.tick):
        simulation.step()
    return simulation


def _branch_timeline_history(
    checkpoints: deque[Checkpoint],
    simulation: Simulation,
) -> None:
    """Discard future checkpoints and create a new history branch."""
    while (
        checkpoints
        and checkpoints[-1].tick >= simulation.clock.tick
    ):
        checkpoints.pop()
    checkpoints.append(
        _capture_timeline_checkpoint(simulation)
    )


def main() -> None:
    CONFIG.validate()

    # Use named RNG streams for generation phase
    rng_streams = RngStreams(CONFIG.run.seed)

    world_generator = WorldGenerator(seed=CONFIG.run.seed, config=CONFIG)
    world = world_generator.generate_world()

    food_rng = rng_streams.get(RngStreamName.FOOD_GEN)
    decoration_rng = rng_streams.get(RngStreamName.DECORATION_GEN)
    agent_rng = rng_streams.get(RngStreamName.AGENT_GEN)

    FoodGenerator(rng=food_rng, config=CONFIG).populate(world=world)
    DecorationGenerator(rng=decoration_rng).populate(world=world)

    agents = AgentGenerator(rng=agent_rng, config=CONFIG).populate(world=world)

    simulation = Simulation(
        world=world,
        agents=agents,
        clock=SimulationClock(),
        seed=CONFIG.run.seed,
        config=CONFIG,
        rng_streams=rng_streams,
    )
    timeline_checkpoints: deque[Checkpoint] = deque(
        [_capture_timeline_checkpoint(simulation)],
        maxlen=TIMELINE_CHECKPOINT_COUNT,
    )
    latest_tick = simulation.clock.tick
    next_checkpoint_tick = TIMELINE_CHECKPOINT_INTERVAL

    renderer = PygameRenderer(world=world, seed=CONFIG.run.seed)
    pygame_clock = pygame.time.Clock()
    simulation_accumulator = 0.0
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                renderer.handle_event(event)

        if renderer.consume_timeline_history_change():
            _branch_timeline_history(
                timeline_checkpoints,
                simulation,
            )
            latest_tick = simulation.clock.tick
            next_checkpoint_tick = (
                simulation.clock.tick
                + TIMELINE_CHECKPOINT_INTERVAL
            )

        target_tick = renderer.consume_pending_timeline_seek()
        if target_tick is not None:
            simulation = _restore_timeline(
                timeline_checkpoints,
                target_tick,
                simulation.config,
            )
            simulation_accumulator = 0.0

        if renderer.should_step():
            if simulation.clock.tick < latest_tick:
                _branch_timeline_history(
                    timeline_checkpoints,
                    simulation,
                )
                latest_tick = simulation.clock.tick
                next_checkpoint_tick = (
                    simulation.clock.tick
                    + TIMELINE_CHECKPOINT_INTERVAL
                )

            ticks_per_second = (
                CONFIG.run.base_simulation_ticks_per_second
                * renderer.steps_per_frame()
            )
            simulation_accumulator += ticks_per_second / CONFIG.run.render_fps
            while simulation_accumulator >= 1.0:
                simulation.step()
                simulation_accumulator -= 1.0
                latest_tick = simulation.clock.tick
                if simulation.clock.tick >= next_checkpoint_tick:
                    timeline_checkpoints.append(
                        _capture_timeline_checkpoint(simulation)
                    )
                    next_checkpoint_tick = (
                        simulation.clock.tick
                        + TIMELINE_CHECKPOINT_INTERVAL
                    )

        for _ in range(renderer.consume_pending_steps()):
            if simulation.clock.tick < latest_tick:
                _branch_timeline_history(
                    timeline_checkpoints,
                    simulation,
                )
                latest_tick = simulation.clock.tick
                next_checkpoint_tick = (
                    simulation.clock.tick
                    + TIMELINE_CHECKPOINT_INTERVAL
                )

            simulation.step()
            latest_tick = simulation.clock.tick
            if simulation.clock.tick >= next_checkpoint_tick:
                timeline_checkpoints.append(
                    _capture_timeline_checkpoint(simulation)
                )
                next_checkpoint_tick = (
                    simulation.clock.tick
                    + TIMELINE_CHECKPOINT_INTERVAL
                )

        timeline_start_tick = max(
            timeline_checkpoints[0].tick,
            latest_tick - TIMELINE_WINDOW_TICKS,
        )
        renderer.render(
            simulation,
            timeline_start_tick=timeline_start_tick,
            timeline_end_tick=latest_tick,
        )
        pygame_clock.tick(CONFIG.run.render_fps)

    renderer.shutdown()


if __name__ == "__main__":
    main()
