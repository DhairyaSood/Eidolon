from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
import random
from math import isfinite

from eidolon.agents.identity import AgentIdentity
from eidolon.agents.phenotype import Phenotype
from eidolon.agents.phenotype_factory import PhenotypeFactory
from eidolon.config import CONFIG, EidolonConfig
from eidolon.world.position import Position


@dataclass
class Agent:
    """A single Eidolon individual.

    Agent is the composed individual entity. Stable biological
    characteristics live in ``phenotype`` while transient simulation
    state remains directly mutable on the agent.
    """

    id: int
    position: Position
    energy: float | None = None
    hunger: float | None = None
    age: int | None = None
    phenotype: Phenotype | None = None
    recent_positions: deque[Position] | None = None
    alive: bool = True
    last_reproduction_tick: int | None = None
    identity: AgentIdentity | None = None
    config: EidolonConfig | None = field(
        default=None,
        repr=False,
        compare=False,
    )
    reproductive_drive: float = 0.0

    def __post_init__(self) -> None:
        config = self.config or CONFIG
        population = config.population

        if self.identity is None:
            self.identity = AgentIdentity(
                agent_id=self.id,
                birth_tick=0,
            )
        elif self.identity.agent_id != self.id:
            raise ValueError(
                "agent identity ID must match Agent.id."
            )

        if (
            isinstance(self.reproductive_drive, bool)
            or not isinstance(self.reproductive_drive, (int, float))
            or not isfinite(self.reproductive_drive)
            or not 0.0 <= self.reproductive_drive <= 1.0
        ):
            raise ValueError(
                "reproductive_drive must be a finite value in [0, 1]."
            )

        if self.phenotype is None:
            self.phenotype = PhenotypeFactory.create_initial(
                config=config,
                rng=random.Random(config.run.seed),
            )

        if self.energy is None:
            self.energy = population.starting_energy

        if self.hunger is None:
            self.hunger = population.starting_hunger

        if self.age is None:
            self.age = population.starting_age

        if (
            self.last_reproduction_tick is not None
            and (
                isinstance(self.last_reproduction_tick, bool)
                or not isinstance(self.last_reproduction_tick, int)
                or self.last_reproduction_tick < 0
            )
        ):
            raise ValueError(
                "last_reproduction_tick must be a non-negative integer."
            )

        if self.recent_positions is None:
            self.recent_positions = deque(
                maxlen=population.recent_memory_size
            )
        elif (
            self.recent_positions.maxlen
            != population.recent_memory_size
        ):
            self.recent_positions = deque(
                self.recent_positions,
                maxlen=population.recent_memory_size,
            )

    @property
    def vision_radius(self) -> int:
        """Compatibility access to the phenotype's vision capability."""

        assert self.phenotype is not None
        return self.phenotype.vision_radius
