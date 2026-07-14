from random import Random

from eidolon.agents.agent import Agent
from eidolon.world.position import Position
from eidolon.world.world import World


class AgentGenerator:
    def __init__(
        self,
        rng: Random,
    ):
        self.rng = rng

    def populate(
        self,
        world: World,
        agent_spawn_probability: float,
    ) -> list[Agent]:

        if not (0 <= agent_spawn_probability <= 1):
            raise ValueError(
                "agent_spawn_probability must be between 0 and 1."
            )

        agents: list[Agent] = []

        occupied_positions: set[Position] = set()

        next_id = 1

        for y in range(world.height):
            for x in range(world.width):

                # Decide whether to spawn on this tile
                if self.rng.random() >= agent_spawn_probability:
                    continue

                position = Position(x, y)

                # Don't spawn on food
                tile = world.get_tile(position)
                if tile.food > 0:
                    continue

                # Don't spawn on an already occupied position
                if position in occupied_positions:
                    continue

                occupied_positions.add(position)

                agents.append(
                    Agent(
                        id=next_id,
                        position=position,
                    )
                )

                next_id += 1

        return agents