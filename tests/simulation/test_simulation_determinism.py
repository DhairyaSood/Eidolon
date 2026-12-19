import random

from eidolon.core.clock import SimulationClock
from eidolon.core.rng import RngStreams, RngStreamName
from eidolon.core.simulation import Simulation
from eidolon.generation.agent_generator import AgentGenerator
from eidolon.generation.decoration_generator import DecorationGenerator
from eidolon.generation.food_generator import FoodGenerator
from eidolon.generation.world_generator import WorldGenerator


WORLD_WIDTH = 60
WORLD_HEIGHT = 40
SEED = 102
AGENT_SPAWN_PROBABILITY = 0.01
TOTAL_TICKS = 200


def create_simulation(seed: int) -> Simulation:
    rng_streams = RngStreams(seed)

    world = WorldGenerator(seed).generate_world(
        WORLD_WIDTH,
        WORLD_HEIGHT,
    )

    FoodGenerator(
        rng_streams.get(RngStreamName.FOOD_GEN)
    ).populate(world)

    DecorationGenerator(
        rng_streams.get(RngStreamName.DECORATION_GEN)
    ).populate(world)

    agents = AgentGenerator(
        rng_streams.get(RngStreamName.AGENT_GEN)
    ).populate(
        world,
        agent_spawn_probability=AGENT_SPAWN_PROBABILITY,
    )

    return Simulation(
        world=world,
        agents=agents,
        clock=SimulationClock(),
        seed=seed,
        rng_streams=rng_streams,
    )


def get_state_signature(
    simulation: Simulation,
) -> tuple:
    tile_state = tuple(
        (
            tile.biome.name if tile.biome else None,
            tile.flora.name if tile.flora else None,
            tile.decoration.name if tile.decoration else None,
            round(tile.food, 6),
            round(tile.food_capacity, 6),
            round(tile.food_growth_rate, 6),
        )
        for row in simulation.world.tiles
        for tile in row
    )

    agent_state = tuple(
        (
            agent.id,
            agent.position.x,
            agent.position.y,
            round(agent.hunger, 6),
            round(agent.energy, 6),
            agent.alive,
            agent.age,
        )
        for agent in simulation.agents
    )

    return (
        tile_state,
        agent_state,
        simulation.clock.tick,
    )


def run_simulation(seed: int) -> tuple:
    simulation = create_simulation(seed)

    for _ in range(TOTAL_TICKS):
        simulation.step()

    return get_state_signature(simulation)


def test_same_seed_produces_identical_simulation_state() -> None:
    state_a = run_simulation(SEED)
    state_b = run_simulation(SEED)

    assert state_a == state_b


def test_different_seed_produces_different_simulation_state() -> None:
    state_a = run_simulation(SEED)
    state_b = run_simulation(SEED + 1)

    assert state_a != state_b