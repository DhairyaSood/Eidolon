from __future__ import annotations

from random import Random

from eidolon.agents.agent import Agent
from eidolon.agents.agent_factory import AgentFactory
from eidolon.agents.identity import AgentIdentity
from eidolon.agents.phenotype_factory import PhenotypeFactory
from eidolon.config import CONFIG, EidolonConfig
from eidolon.world.position import Position
from eidolon.world.world import World


class AgentGenerator:
    """Generate the initial agent population for a world.

    Population placement and biological phenotype generation are kept
    as separate concerns. This is important for deterministic
    experiments: changing trait generation must not silently change
    which world positions receive agents.
    """

    def __init__(
        self,
        rng: Random,
        config: EidolonConfig | None = None,
        *,
        phenotype_rng: Random | None = None,
    ):
        self.rng = rng
        self.config = config or CONFIG

        # The current default phenotype is deterministic, so a
        # dedicated stream is not consumed yet. The explicit RNG
        # boundary is nevertheless established now for future
        # stochastic phenotype distributions.
        self.phenotype_rng = (
            phenotype_rng
            if phenotype_rng is not None
            else Random(self.config.run.seed ^ 0x5EED)
        )

    def populate(
        self,
        world: World,
        agent_spawn_probability: float | None = None,
        population_limit: int | None = None,
    ) -> list[Agent]:
        """Populate a world with initial agents."""

        # If initial_agent_count is set, it takes precedence over spawn_probability
        if initial_agent_count := self.config.population.initial_agent_count:
            spawn_probability = 1.0  # Will be limited by initial_agent_count
            population_limit = initial_agent_count
        else:
            spawn_probability = (
                self.config.population.initial_agent_spawn_probability
                if agent_spawn_probability is None
                else agent_spawn_probability
            )

            if not 0.0 <= spawn_probability <= 1.0:
                raise ValueError(
                    "agent_spawn_probability must be between 0 and 1."
                )

            if population_limit is None:
                population_limit = (
                    self.config.population.initial_population_limit
                )

        if (
            population_limit is not None
            and population_limit <= 0
        ):
            raise ValueError(
                "population_limit must be greater than zero."
            )

        agents: list[Agent] = []
        occupied_positions: set[Position] = set()
        next_id = 1

        for y in range(world.height):
            for x in range(world.width):
                if (
                    population_limit is not None
                    and len(agents) >= population_limit
                ):
                    return agents

                if self.rng.random() >= spawn_probability:
                    continue

                position = Position(x, y)
                tile = world.get_tile(position)

                if (
                    tile.food > 0
                    or position in occupied_positions
                ):
                    continue

                occupied_positions.add(position)

                identity = AgentIdentity(
                    agent_id=next_id,
                )

                phenotype = (
                    PhenotypeFactory.create_initial(
                        config=self.config,
                        rng=self.phenotype_rng,
                    )
                )

                agents.append(
                    AgentFactory.create(
                        identity=identity,
                        position=position,
                        phenotype=phenotype,
                        config=self.config,
                    )
                )

                next_id += 1

        return agents