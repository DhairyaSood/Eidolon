from random import Random

from eidolon.agents.agent import Agent
from eidolon.config import CONFIG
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
        agent_spawn_probability: float | None = None,
        population_limit: int | None = None,
    ) -> list[Agent]:

        spawn_probability = (
            CONFIG.population
            .initial_agent_spawn_probability
            if agent_spawn_probability is None
            else agent_spawn_probability
        )

        if not 0.0 <= spawn_probability <= 1.0:
            raise ValueError(
                "agent_spawn_probability "
                "must be between 0 and 1."
            )

        if population_limit is None:
            population_limit = (
                CONFIG.population
                .initial_population_limit
            )

        if (
            population_limit is not None
            and population_limit <= 0
        ):
            raise ValueError(
                "population_limit must be "
                "greater than zero."
            )

        agents: list[Agent] = []

        occupied_positions: set[
            Position
        ] = set()

        next_id = 1

        for y in range(world.height):
            for x in range(world.width):

                if (
                    population_limit is not None
                    and len(agents)
                    >= population_limit
                ):
                    return agents

                if (
                    self.rng.random()
                    >= spawn_probability
                ):
                    continue

                position = Position(
                    x,
                    y,
                )

                tile = world.get_tile(
                    position
                )

                if tile.food > 0:
                    continue

                if position in occupied_positions:
                    continue

                occupied_positions.add(
                    position
                )

                agents.append(
                    Agent(
                        id=next_id,
                        position=position,
                    )
                )

                next_id += 1

        return agents