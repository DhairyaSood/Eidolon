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

TOTAL_TICKS = 1000

POPULATIONS = {
    "No agents": 0.0,
    "Low population": 0.005,
    "High population": 0.05,
}


def create_simulation(
    seed: int,
    agent_spawn_probability: float,
) -> Simulation:

    world = WorldGenerator(
        seed
    ).generate_world(
        WORLD_WIDTH,
        WORLD_HEIGHT,
    )

    # These remain identical across population tests.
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
        agent_spawn_probability,
    )

    return Simulation(
        world=world,
        agents=agents,
        clock=SimulationClock(),
        seed=seed,
    )


def get_food_statistics(
    simulation: Simulation,
) -> tuple[float, int, int]:

    total_food = 0.0
    food_sources = 0
    depleted_sources = 0

    for row in simulation.world.tiles:

        for tile in row:

            if tile.flora is None:
                continue

            if tile.food_capacity <= 0:
                continue

            food_sources += 1
            total_food += tile.food

            if tile.food <= 0:
                depleted_sources += 1

    return (
        total_food,
        food_sources,
        depleted_sources,
    )


def run_scenario(
    name: str,
    agent_spawn_probability: float,
) -> dict:

    simulation = create_simulation(
        SEED,
        agent_spawn_probability,
    )

    initial_food = get_food_statistics(
        simulation
    )[0]

    initial_agents = len(
        simulation.agents
    )

    for _ in range(TOTAL_TICKS):
        simulation.step()

    final_food, food_sources, depleted_sources = (
        get_food_statistics(simulation)
    )

    alive_agents = sum(
        1
        for agent in simulation.agents
        if agent.alive
    )

    return {
        "name": name,
        "initial_agents": initial_agents,
        "alive_agents": alive_agents,
        "initial_food": initial_food,
        "final_food": final_food,
        "food_consumed_or_lost": (
            initial_food - final_food
        ),
        "food_sources": food_sources,
        "depleted_sources": depleted_sources,
    }


def main() -> None:

    results = []

    for name, spawn_probability in POPULATIONS.items():

        result = run_scenario(
            name,
            spawn_probability,
        )

        results.append(result)

    print(
        f"Resource pressure after "
        f"{TOTAL_TICKS} ticks:\n"
    )

    for result in results:

        print(
            f"{result['name']}:"
        )

        print(
            f"  Initial agents:       "
            f"{result['initial_agents']}"
        )

        print(
            f"  Alive agents:         "
            f"{result['alive_agents']}"
        )

        print(
            f"  Initial food:         "
            f"{result['initial_food']:.2f}"
        )

        print(
            f"  Final food:           "
            f"{result['final_food']:.2f}"
        )

        print(
            f"  Net depletion:           "
            f"{result['food_consumed_or_lost']:.2f}"
        )

        print(
            f"  Food sources:         "
            f"{result['food_sources']}"
        )

        print(
            f"  Depleted sources:     "
            f"{result['depleted_sources']}"
        )

        print()

    no_agents = results[0]
    low_population = results[1]
    high_population = results[2]

    # With no agents, nothing should consume food.
    #
    # Food should therefore never finish below its initial
    # value because the FoodSystem only grows food.
    assert (
        no_agents["final_food"]
        >= no_agents["initial_food"]
    )

    # Higher population should create at least as much
    # resource pressure as the low-population scenario.
    assert (
        high_population["food_consumed_or_lost"]
        >= low_population["food_consumed_or_lost"]
    )

    # The high-population scenario should produce at least
    # as many depleted sources as the low-population case.
    assert (
        high_population["depleted_sources"]
        >= low_population["depleted_sources"]
    )

    print(
        "Resource-pressure test passed."
    )


if __name__ == "__main__":
    main()