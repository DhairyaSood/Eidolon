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


def generate_simulation(seed: int) -> Simulation:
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


def validate_world(
    simulation: Simulation,
) -> None:
    for row in simulation.world.tiles:
        for tile in row:
            assert tile.food >= 0.0
            assert tile.food <= (
                tile.food_capacity + 1e-9
            )

            if tile.flora is not None:
                assert tile.food_capacity > 0.0
                assert tile.food_growth_rate > 0.0
            else:
                assert tile.food == 0.0
                assert tile.food_capacity == 0.0
                assert tile.food_growth_rate == 0.0


def test_headless_simulation_runs_and_preserves_world_invariants() -> None:
    simulation = generate_simulation(SEED)

    initial_agents = len(simulation.agents)

    for tick in range(1, TOTAL_TICKS + 1):
        simulation.step()

        if tick == 1 or tick % 50 == 0:
            validate_world(simulation)

    assert simulation.clock.tick == TOTAL_TICKS
    assert simulation.population_lifecycle.initial_population == initial_agents
    assert len(simulation.agents) == (
        initial_agents
        + simulation.population_lifecycle.births
    )
    assert all(
        0.0 <= agent.reproductive_drive <= 1.0
        for agent in simulation.agents
    )
    assert len({agent.id for agent in simulation.agents}) == len(
        simulation.agents
    )
    living_positions = [
        agent.position
        for agent in simulation.agents
        if agent.alive
    ]
    assert len(set(living_positions)) == len(living_positions)

    validate_world(simulation)