from __future__ import annotations

from collections import deque

import pytest

from eidolon.agents.agent import Agent
from eidolon.agents.agent_factory import AgentFactory
from eidolon.agents.identity import AgentIdentity
from eidolon.agents.phenotype import Phenotype
from eidolon.config import CONFIG
from eidolon.world.position import Position


def test_agent_has_separate_identity_phenotype_and_state() -> None:
    identity = AgentIdentity(
        agent_id=7,
        birth_tick=12,
        parent_ids=(2, 3),
        generation=1,
    )

    phenotype = Phenotype(
        vision_radius=4,
        metabolic_rate=1.2,
        feeding_efficiency=0.9,
    )

    agent = AgentFactory.create(
        identity=identity,
        position=Position(5, 6),
        phenotype=phenotype,
        config=CONFIG,
        energy=80.0,
        hunger=10.0,
        age=12,
    )

    assert agent.id == 7
    assert agent.identity == identity
    assert agent.phenotype == phenotype
    assert agent.position == Position(5, 6)
    assert agent.energy == 80.0
    assert agent.hunger == 10.0
    assert agent.age == 12


def test_agent_uses_configured_initial_state_when_omitted() -> None:
    phenotype = Phenotype(
        vision_radius=2,
        metabolic_rate=1.0,
        feeding_efficiency=1.0,
    )

    agent = AgentFactory.create(
        identity=AgentIdentity(agent_id=1),
        position=Position(0, 0),
        phenotype=phenotype,
        config=CONFIG,
    )

    assert agent.energy == CONFIG.population.starting_energy
    assert agent.hunger == CONFIG.population.starting_hunger
    assert agent.age == CONFIG.population.starting_age
    assert agent.vision_radius == phenotype.vision_radius
    assert agent.recent_positions.maxlen == (
        CONFIG.population.recent_memory_size
    )


def test_agent_can_receive_explicit_recent_positions() -> None:
    history = deque(
        (
            Position(1, 1),
            Position(2, 1),
        ),
        maxlen=CONFIG.population.recent_memory_size,
    )

    phenotype = Phenotype(
        vision_radius=2,
        metabolic_rate=1.0,
        feeding_efficiency=1.0,
    )

    agent = AgentFactory.create(
        identity=AgentIdentity(agent_id=2),
        position=Position(3, 1),
        phenotype=phenotype,
        config=CONFIG,
        recent_positions=history,
    )

    assert tuple(agent.recent_positions) == (
        Position(1, 1),
        Position(2, 1),
    )


def test_agent_rejects_identity_id_mismatch() -> None:
    identity = AgentIdentity(agent_id=10)

    phenotype = Phenotype(
        vision_radius=2,
        metabolic_rate=1.0,
        feeding_efficiency=1.0,
    )

    with pytest.raises(
        ValueError,
        match="identity ID must match Agent.id",
    ):
        Agent(
            id=11,
            position=Position(0, 0),
            identity=identity,
            phenotype=phenotype,
            config=CONFIG,
        )


def test_agent_vision_property_reads_from_phenotype() -> None:
    phenotype = Phenotype(
        vision_radius=6,
        metabolic_rate=1.0,
        feeding_efficiency=1.0,
    )

    agent = AgentFactory.create(
        identity=AgentIdentity(agent_id=3),
        position=Position(0, 0),
        phenotype=phenotype,
        config=CONFIG,
    )

    assert agent.vision_radius == 6
    assert agent.vision_radius == agent.phenotype.vision_radius


def test_agent_tracks_the_last_successful_reproduction() -> None:
    phenotype = Phenotype(vision_radius=2)

    agent = AgentFactory.create(
        identity=AgentIdentity(agent_id=4),
        position=Position(0, 0),
        phenotype=phenotype,
        config=CONFIG,
        last_reproduction_tick=20,
    )

    assert agent.last_reproduction_tick == 20


def test_agent_starts_with_no_reproductive_drive() -> None:
    agent = AgentFactory.create(
        identity=AgentIdentity(agent_id=5),
        position=Position(0, 0),
        phenotype=Phenotype(vision_radius=2),
        config=CONFIG,
    )

    assert agent.reproductive_drive == 0.0


def test_agent_rejects_invalid_reproductive_drive() -> None:
    with pytest.raises(
        ValueError,
        match="reproductive_drive must be a finite value",
    ):
        Agent(
            id=5,
            position=Position(0, 0),
            reproductive_drive=1.1,
            config=CONFIG,
        )


def test_agent_rejects_invalid_last_reproduction_tick() -> None:
    with pytest.raises(
        ValueError,
        match="last_reproduction_tick must be a non-negative integer",
    ):
        Agent(
            id=4,
            position=Position(0, 0),
            last_reproduction_tick=-1,
            config=CONFIG,
        )
