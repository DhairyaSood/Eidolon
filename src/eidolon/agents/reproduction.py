from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Sequence

from eidolon.agents.agent import Agent
from eidolon.agents.agent_factory import AgentFactory
from eidolon.agents.identity import AgentIdentity
from eidolon.agents.inheritance import combine
from eidolon.agents.mutation import mutate
from eidolon.agents.sex import Sex
from eidolon.config import EidolonConfig
from eidolon.world.geometry import chebyshev_distance
from eidolon.world.position import Position
from eidolon.world.world import World


@dataclass(frozen=True, slots=True)
class ReproductionResult:
    offspring: tuple[Agent, ...]
    attempted_pairs: int
    successful_births: int
    mutation_events: int


def is_reproduction_eligible(
    agent: Agent,
    *,
    tick: int,
    config: EidolonConfig,
) -> bool:
    reproduction = config.reproduction
    if not agent.alive:
        return False
    if agent.phenotype is None:
        return False
    if agent.age is None or agent.age < reproduction.maturity_age:
        return False
    if agent.reproductive_drive < reproduction.minimum_drive_to_mate:
        return False
    if agent.hunger is None or agent.hunger > reproduction.maximum_hunger:
        return False
    if agent.energy is None:
        return False
    required_energy = (
        reproduction.parent_energy_cost
        + reproduction.minimum_energy_after_cost
    )
    if agent.energy < required_energy:
        return False
    if agent.last_reproduction_tick is not None:
        elapsed = tick - agent.last_reproduction_tick
        if elapsed < reproduction.cooldown_ticks:
            return False
    return True


def discover_adjacent_pairs(
    agents: Sequence[Agent],
) -> tuple[tuple[Agent, Agent], ...]:
    living = [agent for agent in agents if agent.alive]
    position_index: dict[Position, Agent] = {}
    for agent in living:
        if agent.position in position_index:
            raise ValueError(
                "duplicate living agent positions violate the simulation invariant."
            )
        position_index[agent.position] = agent

    pairs: set[tuple[int, int]] = set()
    for agent in living:
        if agent.phenotype is None:
            continue
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                neighbor = Position(
                    agent.position.x + dx,
                    agent.position.y + dy,
                )
                other = position_index.get(neighbor)
                if other is None or other.phenotype is None:
                    continue
                if agent.phenotype.sex == other.phenotype.sex:
                    continue
                if chebyshev_distance(agent.position, other.position) > 1:
                    continue
                pairs.add(tuple(sorted((agent.id, other.id))))

    agent_by_id = {agent.id: agent for agent in living}
    return tuple(
        (agent_by_id[pair[0]], agent_by_id[pair[1]])
        for pair in sorted(pairs)
    )


def birth_position_candidates(
    *,
    world: World,
    parent_a: Agent,
    parent_b: Agent,
    occupied_positions: set[Position],
) -> tuple[Position, ...]:
    candidates: set[Position] = set()
    for parent in (parent_a, parent_b):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                candidate = Position(
                    parent.position.x + dx,
                    parent.position.y + dy,
                )
                if world.is_inside(candidate):
                    candidates.add(candidate)
    candidates.difference_update(occupied_positions)
    return tuple(
        sorted(candidates, key=lambda position: (position.x, position.y))
    )


class ReproductionSystem:
    def reproduce(
        self,
        *,
        world: World,
        agents: Sequence[Agent],
        tick: int,
        next_agent_id: int,
        config: EidolonConfig,
        reproduction_rng: random.Random,
        mutation_rng: random.Random,
    ) -> ReproductionResult:
        living = [agent for agent in agents if agent.alive]

        pairs = discover_adjacent_pairs(living)
        occupied_positions = {
            agent.position
            for agent in living
        }

        eligible_pairs: list[tuple[Agent, Agent]] = []
        attempted_pairs = 0
        for parent_a, parent_b in pairs:
            attempted_pairs += 1
            if is_reproduction_eligible(
                parent_a,
                tick=tick,
                config=config,
            ) and is_reproduction_eligible(
                parent_b,
                tick=tick,
                config=config,
            ):
                eligible_pairs.append((parent_a, parent_b))

        reproduction_rng.shuffle(eligible_pairs)

        offspring: list[Agent] = []
        reserved_parent_ids: set[int] = set()
        reserved_birth_positions: set[Position] = set()
        mutation_events = 0

        for parent_a, parent_b in eligible_pairs:
            if (
                parent_a.id in reserved_parent_ids
                or parent_b.id in reserved_parent_ids
            ):
                continue

            unavailable = set(occupied_positions)
            unavailable.update(reserved_birth_positions)
            candidates = birth_position_candidates(
                world=world,
                parent_a=parent_a,
                parent_b=parent_b,
                occupied_positions=unavailable,
            )
            if not candidates:
                continue

            conception_probability = (
                config.reproduction.conception_probability
                * min(
                    parent_a.reproductive_drive,
                    parent_b.reproductive_drive,
                )
            )
            if reproduction_rng.random() >= conception_probability:
                continue

            birth_position = reproduction_rng.choice(candidates)
            inherited = combine(
                parent_a.phenotype,
                parent_b.phenotype,
                mutation_rng,
                config,
            )
            mutated, trait_mutation_events = mutate(
                inherited,
                mutation_rng,
                config,
            )
            mutation_events += trait_mutation_events

            sex = (
                Sex.FEMALE
                if reproduction_rng.random()
                < config.phenotype.female_birth_probability
                else Sex.MALE
            )
            phenotype = mutated.with_values(sex=sex)

            reproduction = config.reproduction
            parent_a.energy -= reproduction.parent_energy_cost
            parent_b.energy -= reproduction.parent_energy_cost
            parent_a.reproductive_drive = 0.0
            parent_b.reproductive_drive = 0.0
            parent_a.last_reproduction_tick = tick
            parent_b.last_reproduction_tick = tick

            parent_ids = tuple(sorted((parent_a.id, parent_b.id)))
            identity = AgentIdentity(
                agent_id=next_agent_id,
                birth_tick=tick,
                parent_ids=parent_ids,
                generation=(
                    max(
                        parent_a.identity.generation,
                        parent_b.identity.generation,
                    )
                    + 1
                ),
            )
            child = AgentFactory.create(
                identity=identity,
                position=birth_position,
                phenotype=phenotype,
                config=config,
                energy=reproduction.newborn_energy,
                hunger=reproduction.newborn_hunger,
                age=0,
                alive=True,
                last_reproduction_tick=None,
            )
            offspring.append(child)
            reserved_parent_ids.update(parent_ids)
            reserved_birth_positions.add(birth_position)
            next_agent_id += 1

        return ReproductionResult(
            offspring=tuple(offspring),
            attempted_pairs=attempted_pairs,
            successful_births=len(offspring),
            mutation_events=mutation_events,
        )
