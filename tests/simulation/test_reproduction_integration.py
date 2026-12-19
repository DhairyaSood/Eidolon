from __future__ import annotations

import random
from dataclasses import replace

from eidolon.agents.agent_factory import AgentFactory
from eidolon.agents.identity import AgentIdentity
from eidolon.agents.phenotype import Phenotype
from eidolon.agents.sex import Sex
from eidolon.config import CONFIG
from eidolon.core.clock import SimulationClock
from eidolon.core.rng import RngStreams
from eidolon.core.simulation import Simulation
from eidolon.world.position import Position
from eidolon.world.world import World


def _adjacent_agents(config):
    female = AgentFactory.create(
        identity=AgentIdentity(agent_id=1),
        position=Position(1, 1),
        phenotype=Phenotype(
            vision_radius=2,
            metabolic_rate=1.0,
            feeding_efficiency=1.0,
            sex=Sex.FEMALE,
        ),
        config=config,
        energy=100.0,
        hunger=0.0,
        age=200,
        reproductive_drive=1.0,
    )
    male = AgentFactory.create(
        identity=AgentIdentity(agent_id=2),
        position=Position(1, 2),
        phenotype=Phenotype(
            vision_radius=2,
            metabolic_rate=1.0,
            feeding_efficiency=1.0,
            sex=Sex.MALE,
        ),
        config=config,
        energy=100.0,
        hunger=0.0,
        age=200,
        reproductive_drive=1.0,
    )
    return female, male


def test_reproduction_runs_after_agent_updates_and_newborn_skips_tick() -> None:
    config = replace(
        CONFIG,
        reproduction=replace(
            CONFIG.reproduction,
            maturity_age=0,
            conception_probability=1.0,
        ),
    )
    female, male = _adjacent_agents(config)
    rng_streams = RngStreams(123)
    simulation = Simulation(
        world=World(4, 4),
        agents=[female, male],
        clock=SimulationClock(),
        seed=123,
        config=config,
        rng_streams=rng_streams,
    )
    simulation.update_all_agents = lambda: None

    simulation.step()

    child = simulation.agents[-1]
    assert len(simulation.agents) == 3
    assert child.age == 0
    assert child.last_reproduction_tick is None
    assert child.identity.parent_ids == (1, 2)
    assert simulation.next_agent_id == 4
    assert simulation.population_lifecycle.initial_population == 2
    assert simulation.population_lifecycle.births == 1
    assert simulation.population_lifecycle.reproduction_attempts == 1
    assert simulation.population_lifecycle.successful_matings == 1


def test_manual_birth_pass_updates_lifecycle_and_appends_child() -> None:
    config = replace(
        CONFIG,
        reproduction=replace(
            CONFIG.reproduction,
            maturity_age=0,
            conception_probability=1.0,
        ),
    )
    female, male = _adjacent_agents(config)
    rng_streams = RngStreams(123)
    simulation = Simulation(
        world=World(4, 4),
        agents=[female, male],
        clock=SimulationClock(),
        seed=123,
        config=config,
        rng_streams=rng_streams,
    )

    result = simulation.run_reproduction_pass()

    assert result.successful_births == 1
    assert len(simulation.agents) == 3
    assert simulation.population_lifecycle.births == 1
