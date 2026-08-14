import time
import random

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
REPORT_INTERVAL = 100


def generate_simulation(seed: int) -> Simulation:

    world_generator = WorldGenerator(
        seed=seed
    )

    world = world_generator.generate_world(
        width=WORLD_WIDTH,
        height=WORLD_HEIGHT,
    )

    # Keep generation RNG streams independent.
    food_rng = random.Random(seed + 1)
    decoration_rng = random.Random(seed + 2)
    agent_rng = random.Random(seed + 3)

    FoodGenerator(
        rng=food_rng
    ).populate(
        world=world
    )

    DecorationGenerator(
        rng=decoration_rng
    ).populate(
        world=world
    )

    agents = AgentGenerator(
        rng=agent_rng
    ).populate(
        world=world,
        agent_spawn_probability=AGENT_SPAWN_PROBABILITY,
    )

    return Simulation(
        world=world,
        agents=agents,
        clock=SimulationClock(),
        seed=seed,
    )


def get_food_statistics(
    simulation: Simulation,
) -> tuple[float, float, int, int]:

    total_food = 0.0
    maximum_capacity = 0.0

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
            maximum_capacity += tile.food_capacity

            if tile.food <= 0:
                depleted_sources += 1

    return (
        total_food,
        maximum_capacity,
        food_sources,
        depleted_sources,
    )


def validate_world(
    simulation: Simulation,
) -> None:

    for row in simulation.world.tiles:

        for tile in row:

            # Food must never become negative.
            assert tile.food >= 0.0

            # Food must never exceed the flora's capacity.
            assert tile.food <= (
                tile.food_capacity + 1e-9
            )

            if tile.flora is not None:

                assert tile.food_capacity > 0.0

                assert tile.food_growth_rate > 0.0

            else:

                # A tile without flora should not
                # accidentally contain a food resource.
                assert tile.food == 0.0
                assert tile.food_capacity == 0.0
                assert tile.food_growth_rate == 0.0


def get_state_signature(
    simulation: Simulation,
) -> tuple:

    world = simulation.world

    tile_state = []

    for row in world.tiles:

        for tile in row:

            flora_name = (
                tile.flora.name
                if tile.flora is not None
                else None
            )

            tile_state.append(
                (
                    tile.biome.name
                    if tile.biome is not None
                    else None,
                    flora_name,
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


def main() -> None:

    print(
        f"Creating "
        f"{WORLD_WIDTH}x{WORLD_HEIGHT} "
        f"world..."
    )

    simulation = generate_simulation(SEED)

    initial_agents = len(
        simulation.agents
    )

    initial_food = get_food_statistics(
        simulation
    )

    print(
        f"Initial agents: "
        f"{initial_agents}"
    )

    print(
        f"Initial food: "
        f"{initial_food[0]:.2f}"
    )

    print(
        f"Food-producing tiles: "
        f"{initial_food[2]}"
    )

    print()
    print(
        f"Running "
        f"{TOTAL_TICKS} "
        f"simulation ticks..."
    )

    start_time = time.perf_counter()

    for tick in range(1, TOTAL_TICKS + 1):

        simulation.step()

        if (
            tick % REPORT_INTERVAL == 0
            or tick == 1
        ):

            total_food = get_food_statistics(
                simulation
            )

            alive_agents = sum(
                1
                for agent in simulation.agents
                if agent.alive
            )

            depleted_sources = total_food[3]

            print(
                f"Tick {tick:4d} | "
                f"Alive agents: {alive_agents:4d} | "
                f"Food: {total_food[0]:8.2f} | "
                f"Depleted: {depleted_sources:4d}"
            )

            validate_world(
                simulation
            )

    elapsed_time = (
        time.perf_counter() - start_time
    )

    final_food = get_food_statistics(
        simulation
    )

    alive_agents = sum(
        1
        for agent in simulation.agents
        if agent.alive
    )

    dead_agents = (
        initial_agents
        - alive_agents
    )

    ticks_per_second = (
        TOTAL_TICKS / elapsed_time
        if elapsed_time > 0
        else 0.0
    )

    print()
    print("Simulation complete.")
    print(
        f"Simulation ticks: {simulation.clock.tick}"
    )
    print(
        f"Elapsed wall time: {elapsed_time:.3f}s"
    )
    print(
        f"Simulation speed: {ticks_per_second:.2f} ticks/s"
    )
    print(
        f"Alive agents: {alive_agents}"
    )
    print(
        f"Dead agents: {dead_agents}"
    )
    print(
        f"Final food: {final_food[0]:.2f}"
    )
    print(
        f"Depleted food sources: "
        f"{final_food[3]}"
    )

    validate_world(
        simulation
    )

    print()
    print("All world invariants passed.")


if __name__ == "__main__":
    main()