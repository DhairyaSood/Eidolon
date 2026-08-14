from random import Random

from eidolon.core.clock import SimulationClock
from eidolon.core.simulation import Simulation
from eidolon.generation.agent_generator import AgentGenerator
from eidolon.generation.decoration_generator import (
    DecorationGenerator,
)
from eidolon.generation.food_generator import FoodGenerator
from eidolon.generation.world_generator import WorldGenerator


WORLD_WIDTH = 100
WORLD_HEIGHT = 60

SEED = 102
AGENT_SPAWN_PROBABILITY = 0.01

TOTAL_TICKS = 1000


def create_simulation(seed: int) -> Simulation:
    world = WorldGenerator(
        seed
    ).generate_world(
        WORLD_WIDTH,
        WORLD_HEIGHT,
    )

    FoodGenerator(
        Random(seed + 1)
    ).populate(world)

    DecorationGenerator(
        Random(seed + 2)
    ).populate(world)

    agents = AgentGenerator(
        Random(seed + 3)
    ).populate(
        world,
        AGENT_SPAWN_PROBABILITY,
    )

    return Simulation(
        world=world,
        agents=agents,
        clock=SimulationClock(),
        seed=seed,
    )


def get_state_signature(
    simulation: Simulation,
) -> tuple:

    tile_state = []

    for row in simulation.world.tiles:

        for tile in row:

            biome = (
                tile.biome.name
                if tile.biome is not None
                else None
            )

            flora = (
                tile.flora.name
                if tile.flora is not None
                else None
            )

            decoration = (
                tile.decoration.name
                if tile.decoration is not None
                else None
            )

            tile_state.append(
                (
                    biome,
                    flora,
                    decoration,
                    round(tile.food, 6),
                    round(tile.food_capacity, 6),
                    round(tile.food_growth_rate, 6),
                )
            )

    agent_state = []

    for agent in simulation.agents:

        agent_state.append(
            (
                agent.id,
                agent.position.x,
                agent.position.y,
                round(agent.hunger, 6),
                round(agent.energy, 6),
                agent.alive,
                agent.age,
            )
        )

    return (
        tuple(tile_state),
        tuple(agent_state),
        simulation.clock.tick,
    )


def run_simulation(
    seed: int,
    ticks: int,
) -> tuple:

    simulation = create_simulation(seed)

    for _ in range(ticks):
        simulation.step()

    return get_state_signature(
        simulation
    )


def main() -> None:

    print(
        f"Running two identical "
        f"simulations for {TOTAL_TICKS} ticks..."
    )

    state_a = run_simulation(
        SEED,
        TOTAL_TICKS,
    )

    state_b = run_simulation(
        SEED,
        TOTAL_TICKS,
    )

    assert state_a == state_b

    print(
        "Same seed produces identical "
        "simulation state."
    )

    different_seed_state = run_simulation(
        SEED + 1,
        TOTAL_TICKS,
    )

    assert state_a != different_seed_state

    print(
        "Different seed produces a different "
        "simulation state."
    )

    print(
        "Determinism test passed."
    )


if __name__ == "__main__":
    main()