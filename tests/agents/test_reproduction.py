from __future__ import annotations

import random
from dataclasses import replace

from eidolon.agents.agent_factory import AgentFactory
from eidolon.agents.identity import AgentIdentity
from eidolon.agents.phenotype import Phenotype
from eidolon.agents.reproduction import (
    ReproductionSystem,
    birth_position_candidates,
    discover_adjacent_pairs,
    is_reproduction_eligible,
)
from eidolon.agents.sex import Sex
from eidolon.config import CONFIG
from eidolon.world.position import Position
from eidolon.world.world import World


def _agent(
    agent_id: int,
    position: Position,
    *,
    sex: Sex,
    age: int = 200,
    energy: float = 100.0,
    hunger: float = 0.0,
    birth_tick: int = 0,
    parent_ids: tuple[int, int] | tuple[()] = (),
) -> object:
    identity = (
        AgentIdentity(
            agent_id=agent_id,
            birth_tick=birth_tick,
            parent_ids=parent_ids,
            generation=1 if parent_ids else 0,
        )
        if parent_ids
        else AgentIdentity(agent_id=agent_id, birth_tick=birth_tick)
    )
    return AgentFactory.create(
        identity=identity,
        position=position,
        phenotype=Phenotype(
            vision_radius=2,
            metabolic_rate=1.0,
            feeding_efficiency=1.0,
            sex=sex,
        ),
        config=CONFIG,
        energy=energy,
        hunger=hunger,
        age=age,
        reproductive_drive=1.0,
    )


def test_pair_discovery_emits_one_opposite_sex_adjacent_pair() -> None:
    female = _agent(1, Position(1, 1), sex=Sex.FEMALE)
    male = _agent(2, Position(1, 2), sex=Sex.MALE)

    pairs = discover_adjacent_pairs((female, male))

    assert pairs == ((female, male),)


def test_pair_discovery_does_not_emit_same_sex_pair() -> None:
    female_a = _agent(1, Position(1, 1), sex=Sex.FEMALE)
    female_b = _agent(2, Position(1, 2), sex=Sex.FEMALE)

    assert discover_adjacent_pairs((female_a, female_b)) == ()


def test_eligibility_rejects_maturity_hunger_energy_and_cooldown() -> None:
    config = replace(
        CONFIG,
        reproduction=replace(
            CONFIG.reproduction,
            maturity_age=200,
        ),
    )
    mature = _agent(1, Position(0, 0), sex=Sex.FEMALE)
    immature = _agent(2, Position(1, 0), sex=Sex.MALE, age=199)
    hungry = _agent(3, Position(2, 0), sex=Sex.FEMALE, hunger=26.0)
    low_energy = _agent(4, Position(3, 0), sex=Sex.MALE, energy=64.0)
    cooled_down = _agent(5, Position(4, 0), sex=Sex.FEMALE)
    cooled_down.last_reproduction_tick = 0
    low_drive = _agent(6, Position(5, 0), sex=Sex.MALE)
    low_drive.reproductive_drive = (
        config.reproduction.minimum_drive_to_mate - 0.01
    )

    assert is_reproduction_eligible(mature, tick=200, config=config)
    assert not is_reproduction_eligible(immature, tick=200, config=config)
    assert not is_reproduction_eligible(hungry, tick=200, config=config)
    assert not is_reproduction_eligible(low_energy, tick=200, config=config)
    assert not is_reproduction_eligible(cooled_down, tick=50, config=config)
    assert not is_reproduction_eligible(low_drive, tick=200, config=config)


def test_successful_birth_charges_parents_and_creates_independent_child() -> None:
    config = replace(
        CONFIG,
        reproduction=replace(
            CONFIG.reproduction,
            minimum_energy_after_cost=45.0,
            parent_energy_cost=20.0,
            newborn_energy=30.0,
            newborn_hunger=0.0,
            conception_probability=1.0,
        ),
    )
    female = _agent(1, Position(1, 1), sex=Sex.FEMALE, energy=100.0)
    male = _agent(2, Position(1, 2), sex=Sex.MALE, energy=100.0)
    female.config = config
    male.config = config
    world = World(4, 4)

    result = ReproductionSystem().reproduce(
        world=world,
        agents=(female, male),
        tick=200,
        next_agent_id=3,
        config=config,
        reproduction_rng=random.Random(12),
        mutation_rng=random.Random(34),
    )

    assert result.successful_births == 1
    assert result.attempted_pairs == 1
    assert len(result.offspring) == 1
    assert female.energy == 80.0
    assert male.energy == 80.0
    assert female.last_reproduction_tick == 200
    assert male.last_reproduction_tick == 200
    assert female.reproductive_drive == 0.0
    assert male.reproductive_drive == 0.0

    child = result.offspring[0]
    assert child.id == 3
    assert child.age == 0
    assert child.energy == 30.0
    assert child.hunger == 0.0
    assert child.last_reproduction_tick is None
    assert child.identity.birth_tick == 200
    assert child.identity.parent_ids == (1, 2)
    assert child.identity.generation == 1
    assert child.phenotype is not female.phenotype
    assert child.phenotype is not male.phenotype


def test_no_free_birth_position_produces_no_cost_or_cooldown() -> None:
    world = World(3, 3)
    parent_a = _agent(1, Position(1, 1), sex=Sex.FEMALE)
    parent_b = _agent(2, Position(1, 2), sex=Sex.MALE)
    occupied = {
        Position(1, 1),
        Position(1, 2),
        Position(0, 0),
        Position(1, 0),
        Position(2, 0),
        Position(0, 1),
        Position(2, 1),
        Position(0, 2),
        Position(2, 2),
    }

    candidates = birth_position_candidates(
        world=world,
        parent_a=parent_a,
        parent_b=parent_b,
        occupied_positions=occupied,
    )

    assert candidates == ()
    assert parent_a.energy == 100.0
    assert parent_b.energy == 100.0
    assert parent_a.last_reproduction_tick is None
    assert parent_b.last_reproduction_tick is None


def test_population_size_does_not_block_reproduction() -> None:
    config = replace(
        CONFIG,
        reproduction=replace(
            CONFIG.reproduction,
            conception_probability=1.0,
        ),
    )
    female = _agent(1, Position(1, 1), sex=Sex.FEMALE)
    male = _agent(2, Position(1, 2), sex=Sex.MALE)
    world = World(2, 2)

    result = ReproductionSystem().reproduce(
        world=world,
        agents=(female, male),
        tick=200,
        next_agent_id=3,
        config=config,
        reproduction_rng=random.Random(1),
        mutation_rng=random.Random(2),
    )

    assert result.successful_births == 1
    assert result.attempted_pairs == 1


def test_ineligible_pair_reaching_eligibility_check_is_counted_as_attempt() -> None:
    config = replace(
        CONFIG,
        reproduction=replace(
            CONFIG.reproduction,
            maturity_age=200,
        ),
    )
    female = _agent(1, Position(1, 1), sex=Sex.FEMALE, age=199)
    male = _agent(2, Position(1, 2), sex=Sex.MALE)
    world = World(4, 4)

    result = ReproductionSystem().reproduce(
        world=world,
        agents=(female, male),
        tick=200,
        next_agent_id=3,
        config=config,
        reproduction_rng=random.Random(1),
        mutation_rng=random.Random(2),
    )

    assert result.attempted_pairs == 1
    assert result.successful_births == 0


def test_zero_conception_probability_does_not_charge_parents() -> None:
    config = replace(
        CONFIG,
        reproduction=replace(
            CONFIG.reproduction,
            conception_probability=0.0,
        ),
    )
    female = _agent(1, Position(1, 1), sex=Sex.FEMALE)
    male = _agent(2, Position(1, 2), sex=Sex.MALE)

    result = ReproductionSystem().reproduce(
        world=World(4, 4),
        agents=(female, male),
        tick=200,
        next_agent_id=3,
        config=config,
        reproduction_rng=random.Random(12),
        mutation_rng=random.Random(34),
    )

    assert result.successful_births == 0
    assert female.energy == 100.0
    assert male.energy == 100.0
    assert female.last_reproduction_tick is None
    assert male.last_reproduction_tick is None


def test_one_thousand_seeded_pair_simulations_produce_valid_births() -> None:
    config = replace(
        CONFIG,
        reproduction=replace(
            CONFIG.reproduction,
            conception_probability=1.0,
        ),
    )
    system = ReproductionSystem()

    for seed in range(1000):
        female = _agent(
            1,
            Position(1, 1),
            sex=Sex.FEMALE,
        )
        male = _agent(
            2,
            Position(1, 2),
            sex=Sex.MALE,
        )
        female.config = config
        male.config = config
        result = system.reproduce(
            world=World(4, 4),
            agents=(female, male),
            tick=200,
            next_agent_id=3,
            config=config,
            reproduction_rng=random.Random(seed),
            mutation_rng=random.Random(seed + 1000),
        )

        assert result.successful_births == 1
        assert result.attempted_pairs == 1
        assert len(result.offspring) == 1
        assert result.offspring[0].identity.parent_ids == (1, 2)
        assert result.offspring[0].identity.agent_id == 3
