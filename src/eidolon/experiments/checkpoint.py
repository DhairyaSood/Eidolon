from __future__ import annotations

import copy
import random
from collections import deque
from dataclasses import dataclass
from typing import Any

from eidolon.agents.agent import Agent
from eidolon.agents.agent_factory import AgentFactory
from eidolon.agents.identity import AgentIdentity
from eidolon.agents.phenotype import Phenotype
from eidolon.config import EidolonConfig
from eidolon.core.clock import SimulationClock
from eidolon.core.population_lifecycle import PopulationLifecycle
from eidolon.core.simulation import Simulation
from eidolon.world.position import Position


CHECKPOINT_SCHEMA_VERSION = 5


@dataclass(frozen=True, slots=True)
class AgentState:
    """Complete checkpoint state for one agent."""

    identity: AgentIdentity
    phenotype: Phenotype
    position: Position
    energy: float
    hunger: float
    age: int
    recent_positions: tuple[Position, ...]
    alive: bool
    last_reproduction_tick: int | None
    reproductive_drive: float


@dataclass(frozen=True, slots=True)
class Checkpoint:
    """Deterministic simulation checkpoint."""

    world_state: Any
    agents: tuple[AgentState, ...]
    tick: int
    rng_state: object
    scenario_id: str
    config_fingerprint: str
    reproduction_rng_state: object | None = None
    mutation_rng_state: object | None = None
    next_agent_id: int | None = None
    population_lifecycle: PopulationLifecycle | None = None
    schema_version: int = CHECKPOINT_SCHEMA_VERSION
    mortality_rng_state: object | None = None

    @classmethod
    def capture(
        cls,
        simulation: Simulation,
        *,
        scenario_id: str,
        config_fingerprint: str,
    ) -> "Checkpoint":
        """Capture the complete restorable simulation state."""

        agents = tuple(
            AgentState(
                identity=AgentIdentity(
                    agent_id=agent.identity.agent_id,
                    birth_tick=agent.identity.birth_tick,
                    parent_ids=tuple(
                        agent.identity.parent_ids
                    ),
                    generation=agent.identity.generation,
                ),
                phenotype=Phenotype(
                    vision_radius=(
                        agent.phenotype.vision_radius
                    ),
                    metabolic_rate=(
                        agent.phenotype.metabolic_rate
                    ),
                    feeding_efficiency=(
                        agent.phenotype.feeding_efficiency
                    ),
                    sex=agent.phenotype.sex,
                ),
                position=Position(
                    agent.position.x,
                    agent.position.y,
                ),
                energy=float(agent.energy),
                hunger=float(agent.hunger),
                age=int(agent.age),
                recent_positions=tuple(
                    Position(
                        position.x,
                        position.y,
                    )
                    for position in agent.recent_positions
                ),
                alive=bool(agent.alive),
                last_reproduction_tick=(
                    agent.last_reproduction_tick
                ),
                reproductive_drive=float(
                    agent.reproductive_drive
                ),
            )
            for agent in simulation.agents
        )

        return cls(
            world_state=copy.deepcopy(
                simulation.world
            ),
            agents=agents,
            tick=simulation.clock.tick,
            rng_state=copy.deepcopy(
                simulation.random.getstate()
            ),
            reproduction_rng_state=copy.deepcopy(
                simulation.reproduction_rng.getstate()
            ),
            mutation_rng_state=copy.deepcopy(
                simulation.mutation_rng.getstate()
            ),
            mortality_rng_state=copy.deepcopy(
                simulation.mortality_rng.getstate()
            ),
            next_agent_id=int(
                simulation.next_agent_id
            ),
            population_lifecycle=PopulationLifecycle(
                initial_population=(
                    simulation.population_lifecycle.initial_population
                ),
                births=simulation.population_lifecycle.births,
                reproduction_attempts=(
                    simulation.population_lifecycle.reproduction_attempts
                ),
                successful_matings=(
                    simulation.population_lifecycle.successful_matings
                ),
                mutation_events=(
                    simulation.population_lifecycle.mutation_events
                ),
            ),
            scenario_id=scenario_id,
            config_fingerprint=config_fingerprint,
        )

    def restore(
        self,
        config: EidolonConfig,
        *,
        expected_scenario_id: str | None = None,
        expected_config_fingerprint: str | None = None,
    ) -> Simulation:
        """Restore an independent simulation from this checkpoint."""

        if (
            self.schema_version
            != CHECKPOINT_SCHEMA_VERSION
        ):
            raise ValueError(
                "unsupported checkpoint schema version: "
                f"{self.schema_version}"
            )

        if (
            expected_scenario_id is not None
            and self.scenario_id
            != expected_scenario_id
        ):
            raise ValueError(
                f"checkpoint belongs to scenario "
                f"'{self.scenario_id}', not "
                f"'{expected_scenario_id}'."
            )

        if (
            expected_config_fingerprint is not None
            and self.config_fingerprint
            != expected_config_fingerprint
        ):
            raise ValueError(
                "checkpoint configuration fingerprint "
                "is incompatible with the requested state."
            )

        world = copy.deepcopy(
            self.world_state
        )

        agents = [
            AgentFactory.create(
                identity=AgentIdentity(
                    agent_id=state.identity.agent_id,
                    birth_tick=state.identity.birth_tick,
                    parent_ids=tuple(
                        state.identity.parent_ids
                    ),
                    generation=state.identity.generation,
                ),
                position=Position(
                    state.position.x,
                    state.position.y,
                ),
                phenotype=Phenotype(
                    vision_radius=(
                        state.phenotype.vision_radius
                    ),
                    metabolic_rate=(
                        state.phenotype.metabolic_rate
                    ),
                    feeding_efficiency=(
                        state.phenotype.feeding_efficiency
                    ),
                    sex=state.phenotype.sex,
                ),
                config=config,
                energy=state.energy,
                hunger=state.hunger,
                age=state.age,
                recent_positions=deque(
                    (
                        Position(
                            position.x,
                            position.y,
                        )
                        for position in state.recent_positions
                    ),
                    maxlen=config.population.recent_memory_size,
                ),
                alive=state.alive,
                last_reproduction_tick=(
                    state.last_reproduction_tick
                ),
                reproductive_drive=state.reproductive_drive,
            )
            for state in self.agents
        ]

        rng = random.Random()
        rng.setstate(
            copy.deepcopy(self.rng_state)
        )
        reproduction_rng = random.Random()
        if self.reproduction_rng_state is not None:
            reproduction_rng.setstate(
                copy.deepcopy(
                    self.reproduction_rng_state
                )
            )
        mutation_rng = random.Random()
        if self.mutation_rng_state is not None:
            mutation_rng.setstate(
                copy.deepcopy(
                    self.mutation_rng_state
                )
            )
        mortality_rng = random.Random()
        if self.mortality_rng_state is not None:
            mortality_rng.setstate(
                copy.deepcopy(
                    self.mortality_rng_state
                )
            )

        lifecycle = (
            copy.deepcopy(
                self.population_lifecycle
            )
            if self.population_lifecycle is not None
            else None
        )

        clock = SimulationClock()
        clock.tick = self.tick

        return Simulation(
            world=world,
            agents=agents,
            clock=clock,
            seed=config.run.seed,
            config=config,
            rng=rng,
            reproduction_rng=reproduction_rng,
            mutation_rng=mutation_rng,
            mortality_rng=mortality_rng,
            next_agent_id=self.next_agent_id,
            population_lifecycle=lifecycle,
        )