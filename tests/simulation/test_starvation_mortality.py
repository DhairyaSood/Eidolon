import random
from dataclasses import replace

from eidolon.agents.agent import Agent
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


def _starved_simulation(
    death_probability: float,
) -> tuple[Simulation, Agent]:
    config = replace(
        CONFIG,
        needs=replace(
            CONFIG.needs,
            starvation_death_probability=death_probability,
        ),
        mortality=replace(
            CONFIG.mortality,
            random_death_probability=0.0,
            newborn_mortality_probability=0.0,
            old_age_death_probability=0.0,
        ),
    )
    agent = AgentFactory.create(
        identity=AgentIdentity(agent_id=1),
        position=Position(1, 1),
        phenotype=Phenotype(
            vision_radius=2,
            sex=Sex.FEMALE,
        ),
        config=config,
        energy=0.0,
    )
    rng_streams = RngStreams(123)
    # Replace the mortality stream with a deterministic one for testing
    rng_streams._streams["mortality"] = random.Random(1)
    simulation = Simulation(
        world=World(3, 3),
        agents=[agent],
        clock=SimulationClock(),
        seed=123,
        config=config,
        rng_streams=rng_streams,
    )
    return simulation, agent


def test_zero_starvation_death_probability_keeps_starved_agent_alive() -> None:
    simulation, agent = _starved_simulation(0.0)

    simulation.update_needs(agent)

    assert agent.alive
    assert agent.energy == 0.0


def test_certain_starvation_death_probability_kills_starved_agent() -> None:
    simulation, agent = _starved_simulation(1.0)

    simulation.update_needs(agent)

    assert not agent.alive
