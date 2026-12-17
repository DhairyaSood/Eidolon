from __future__ import annotations

from dataclasses import replace

from eidolon.agents.agent_factory import AgentFactory
from eidolon.agents.identity import AgentIdentity
from eidolon.agents.phenotype import Phenotype
from eidolon.agents.sex import Sex
from eidolon.config import CONFIG
from eidolon.core.clock import SimulationClock
from eidolon.core.simulation import Simulation
from eidolon.experiments.checkpoint import Checkpoint
from eidolon.world.position import Position
from eidolon.world.world import World


def test_checkpoint_restores_reproduction_state_and_branches_are_isolated() -> None:
    config = replace(
        CONFIG,
        reproduction=replace(
            CONFIG.reproduction,
            maturity_age=0,
            conception_probability=1.0,
        ),
    )
    female = AgentFactory.create(
        identity=AgentIdentity(agent_id=1),
        position=Position(1, 1),
        phenotype=Phenotype(vision_radius=2, sex=Sex.FEMALE),
        config=config,
        energy=100.0,
        age=200,
        reproductive_drive=1.0,
    )
    male = AgentFactory.create(
        identity=AgentIdentity(agent_id=2),
        position=Position(1, 2),
        phenotype=Phenotype(vision_radius=2, sex=Sex.MALE),
        config=config,
        energy=100.0,
        age=200,
        reproductive_drive=1.0,
    )
    original = Simulation(
        world=World(4, 4),
        agents=[female, male],
        clock=SimulationClock(),
        seed=123,
        config=config,
    )
    original.update_all_agents = lambda: None
    original.step()
    original.agents[0].reproductive_drive = 0.73

    checkpoint = Checkpoint.capture(
        original,
        scenario_id="test",
        config_fingerprint="test-fingerprint",
    )
    branch_a = checkpoint.restore(config)
    branch_b = checkpoint.restore(config)
    assert branch_a.mortality_rng.getstate() == original.mortality_rng.getstate()
    assert branch_b.mortality_rng.getstate() == original.mortality_rng.getstate()
    branch_a.update_all_agents = lambda: None
    branch_b.update_all_agents = lambda: None

    branch_a.step()
    branch_b.step()

    assert [
        (
            agent.id,
            agent.identity.generation,
            agent.phenotype.sex,
            agent.last_reproduction_tick,
            agent.reproductive_drive,
        )
        for agent in branch_a.agents
    ] == [
        (
            agent.id,
            agent.identity.generation,
            agent.phenotype.sex,
            agent.last_reproduction_tick,
            agent.reproductive_drive,
        )
        for agent in branch_b.agents
    ]

    branch_a.agents[0].phenotype = Phenotype(
        vision_radius=8,
        sex=Sex.MALE,
    )
    assert branch_b.agents[0].phenotype.vision_radius != 8
