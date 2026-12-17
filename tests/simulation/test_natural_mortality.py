import random
from dataclasses import replace

from eidolon.agents.agent import Agent
from eidolon.agents.agent_factory import AgentFactory
from eidolon.agents.identity import AgentIdentity
from eidolon.agents.phenotype import Phenotype
from eidolon.agents.sex import Sex
from eidolon.config import CONFIG, MortalityConfig
from eidolon.core.clock import SimulationClock
from eidolon.core.simulation import Simulation
from eidolon.world.position import Position
from eidolon.world.world import World


def _simulation(
    *,
    age: int,
    mortality: MortalityConfig,
    maturity_age: int = 50,
    drive_increase_per_tick: float = 0.005,
    energy: float = 100.0,
    hunger: float = 0.0,
) -> tuple[Simulation, Agent]:
    config = replace(
        CONFIG,
        mortality=mortality,
        needs=replace(
            CONFIG.needs,
            starvation_death_probability=0.0,
        ),
        reproduction=replace(
            CONFIG.reproduction,
            maturity_age=maturity_age,
            drive_increase_per_tick=drive_increase_per_tick,
        ),
    )
    agent = AgentFactory.create(
        identity=AgentIdentity(agent_id=1),
        position=Position(1, 1),
        phenotype=Phenotype(vision_radius=2, sex=Sex.FEMALE),
        config=config,
        age=age,
        energy=energy,
        hunger=hunger,
    )
    simulation = Simulation(
        world=World(3, 3),
        agents=[agent],
        clock=SimulationClock(),
        seed=123,
        config=config,
        mortality_rng=random.Random(1),
    )
    return simulation, agent


def _no_mortality():
    return replace(
        CONFIG.mortality,
        random_death_probability=0.0,
        newborn_mortality_probability=0.0,
        newborn_mortality_age=50,
        old_age_start=800,
        old_age_death_probability=0.0,
    )


def test_random_mortality_can_kill_a_healthy_adult() -> None:
    mortality = replace(
        _no_mortality(),
        random_death_probability=1.0,
    )
    simulation, agent = _simulation(age=100, mortality=mortality)

    simulation.update_needs(agent)

    assert not agent.alive


def test_newborn_mortality_only_applies_during_early_life() -> None:
    mortality = replace(
        _no_mortality(),
        newborn_mortality_probability=1.0,
    )
    newborn_simulation, newborn = _simulation(
        age=0,
        mortality=mortality,
    )
    juvenile_simulation, juvenile = _simulation(
        age=50,
        mortality=mortality,
    )

    newborn_simulation.update_needs(newborn)
    juvenile_simulation.update_needs(juvenile)

    assert not newborn.alive
    assert juvenile.alive


def test_old_age_mortality_starts_at_configured_age() -> None:
    mortality = replace(
        _no_mortality(),
        newborn_mortality_age=0,
        old_age_start=10,
        old_age_death_probability=1.0,
    )
    before_old_age_simulation, before_old_age = _simulation(
        age=8,
        mortality=mortality,
    )
    old_age_simulation, old_age = _simulation(
        age=9,
        mortality=mortality,
    )

    before_old_age_simulation.update_needs(before_old_age)
    old_age_simulation.update_needs(old_age)

    assert before_old_age.alive
    assert not old_age.alive


def test_reproductive_drive_builds_only_for_mature_healthy_agents() -> None:
    simulation, agent = _simulation(
        age=0,
        mortality=_no_mortality(),
        maturity_age=2,
        drive_increase_per_tick=0.25,
    )

    simulation.update_needs(agent)
    assert agent.reproductive_drive == 0.0

    simulation.update_needs(agent)
    assert agent.reproductive_drive == 0.25

    agent.hunger = simulation.config.reproduction.maximum_hunger + 1
    simulation.update_needs(agent)
    assert agent.reproductive_drive == 0.25

    agent.hunger = 0.0
    for _ in range(5):
        simulation.update_needs(agent)

    assert agent.reproductive_drive == 1.0
