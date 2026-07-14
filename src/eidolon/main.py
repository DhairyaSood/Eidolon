from eidolon.world.world import World

from eidolon.core.clock import SimulationClock
from eidolon.core.simulation import Simulation

from eidolon.generation.food_generator import FoodGenerator
from eidolon.generation.agent_generator import AgentGenerator


def main():

    # ----------------------------------
    # Create world
    # ----------------------------------

    world = World(
        width=30,
        height=20,
    )

    # ----------------------------------
    # Create simulation
    # ----------------------------------

    simulation = Simulation(
        world=world,
        agents=[],
        clock=SimulationClock(),
        seed=42,
    )

    # ----------------------------------
    # Populate world
    # ----------------------------------

    food_generator = FoodGenerator(
        simulation.random,
    )

    food_generator.populate(
        world=world,
        food_spawn_probability=0.10,
        max_food_per_tile=10,
    )

    agent_generator = AgentGenerator(
        simulation.random,
    )

    simulation.agents.extend(
        agent_generator.populate(
            world=world,
            agent_spawn_probability=0.03,
        )
    )

    # ----------------------------------
    # Debug information
    # ----------------------------------

    print(f"Agents spawned : {len(simulation.agents)}")

    food_tiles = 0
    total_food = 0.0

    for row in world.tiles:
        for tile in row:
            if tile.food > 0:
                food_tiles += 1
                total_food += tile.food

    print(f"Food tiles    : {food_tiles}")
    print(f"Total food    : {total_food:.2f}")
    print()

    # ----------------------------------
    # Run simulation
    # ----------------------------------

    print("Spawned agents:")

    for agent in simulation.agents:
        print(agent.id, agent.position)
    for _ in range(10):

        simulation.step()

        print(f"Tick {simulation.clock.tick}")

        for agent in simulation.agents:
            print(
                f"Agent {agent.id:2} | "
                f"Position {agent.position} | "
                f"Energy {agent.energy:6.1f} | "
                f"Hunger {agent.hunger:5.1f}"
            )

        print("-" * 70)


if __name__ == "__main__":
    main()