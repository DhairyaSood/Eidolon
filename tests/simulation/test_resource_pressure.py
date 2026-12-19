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
TOTAL_TICKS = 200


def create_simulation(
    seed: int,
    spawn_probability: float,
) -> Simulation:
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
        agent_spawn_probability=spawn_probability,
    )

    return Simulation(
        world=world,
        agents=agents,
        clock=SimulationClock(),
        seed=seed,
        rng_streams=rng_streams,
    )


def get_food_statistics(
    simulation: Simulation,
) -> tuple[float, int]:
    total_food = 0.0
    depleted_sources = 0

    for row in simulation.world.tiles:
        for tile in row:
            if tile.flora is None:
                continue

            if tile.food_capacity <= 0:
                continue

            total_food += tile.food

            if tile.food <= 0:
                depleted_sources += 1

    return total_food, depleted_sources


def run_scenario(
    spawn_probability: float,
) -> dict[str, float | int]:
    simulation = create_simulation(
        SEED,
        spawn_probability,
    )

    initial_food = get_food_statistics(simulation)[0]
    initial_agents = len(simulation.agents)

    for _ in range(TOTAL_TICKS):
        simulation.step()

    final_food, depleted_sources = get_food_statistics(
        simulation
    )

    alive_agents = sum(
        agent.alive
        for agent in simulation.agents
    )

    return {
        "initial_agents": initial_agents,
        "alive_agents": alive_agents,
        "initial_food": initial_food,
        "final_food": final_food,
        "net_depletion": initial_food - final_food,
        "depleted_sources": depleted_sources,
    }


def test_resource_pressure_increases_with_population() -> None:
    no_agents = run_scenario(0.0)
    low_population = run_scenario(0.005)
    high_population = run_scenario(0.05)

    assert (
        no_agents["final_food"]
        >= no_agents["initial_food"]
    )

    assert (
        high_population["net_depletion"]
        >= low_population["net_depletion"]
    )

    assert (
        high_population["depleted_sources"]
        >= low_population["depleted_sources"]
    )