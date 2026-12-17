from __future__ import annotations

from collections import deque

from eidolon.agents.agent import Agent
from eidolon.agents.identity import AgentIdentity
from eidolon.agents.phenotype import Phenotype
from eidolon.config import EidolonConfig
from eidolon.world.position import Position


class AgentFactory:
    """Construct Eidolon agents from explicit biological inputs.

    The factory is intentionally limited to agent construction.
    Population placement, phenotype generation, reproduction,
    mutation, and simulation updates belong to other systems.
    """

    @staticmethod
    def create(
        *,
        identity: AgentIdentity,
        position: Position,
        phenotype: Phenotype,
        config: EidolonConfig,
        energy: float | None = None,
        hunger: float | None = None,
        age: int | None = None,
        alive: bool = True,
        last_reproduction_tick: int | None = None,
        recent_positions: deque[Position] | None = None,
        reproductive_drive: float = 0.0,
    ) -> Agent:
        """Create an agent from explicit identity and phenotype.

        When physiological state is omitted, the configured initial
        population state is used.

        The phenotype is supplied explicitly so that this same
        construction path can later be used for:

        - initial population creation,
        - reproduction,
        - inheritance,
        - mutation,
        - deterministic checkpoint restoration.
        """

        return Agent(
            id=identity.agent_id,
            identity=identity,
            position=position,
            phenotype=phenotype,
            energy=(
                config.population.starting_energy
                if energy is None
                else energy
            ),
            hunger=(
                config.population.starting_hunger
                if hunger is None
                else hunger
            ),
            age=(
                config.population.starting_age
                if age is None
                else age
            ),
            recent_positions=recent_positions,
            alive=alive,
            last_reproduction_tick=last_reproduction_tick,
            config=config,
            reproductive_drive=reproductive_drive,
        )
