from dataclasses import replace

import pytest

from eidolon.agents.agent_factory import AgentFactory
from eidolon.agents.identity import AgentIdentity
from eidolon.agents.phenotype import Phenotype
from eidolon.agents.sex import Sex
from eidolon.config import CONFIG
from eidolon.core.clock import SimulationClock
from eidolon.core.simulation import Simulation
from eidolon.experiments.metrics import default_metric_registry
from eidolon.experiments.scenario import classify_override
from eidolon.world.position import Position
from eidolon.world.world import World


def test_reproduction_metrics_read_lifecycle_and_alive_sexes() -> None:
    female = AgentFactory.create(
        identity=AgentIdentity(agent_id=1),
        position=Position(0, 0),
        phenotype=Phenotype(vision_radius=2, sex=Sex.FEMALE),
        config=CONFIG,
        reproductive_drive=0.2,
    )
    male = AgentFactory.create(
        identity=AgentIdentity(agent_id=3, parent_ids=(1, 2), generation=1),
        position=Position(1, 0),
        phenotype=Phenotype(vision_radius=2, sex=Sex.MALE),
        config=CONFIG,
        reproductive_drive=0.4,
    )
    simulation = Simulation(
        world=World(4, 4),
        agents=[female, male],
        clock=SimulationClock(),
        seed=1,
        config=CONFIG,
    )
    simulation.population_lifecycle.births = 1
    simulation.population_lifecycle.reproduction_attempts = 2
    simulation.population_lifecycle.successful_matings = 1
    simulation.population_lifecycle.mutation_events = 3
    simulation.clock.tick = 10

    registry = default_metric_registry()

    assert registry.get("population.initial").calculate(simulation) == 2.0
    assert registry.get("population.births").calculate(simulation) == 1.0
    assert registry.get("population.reproduction_attempts").calculate(simulation) == 2.0
    assert registry.get("population.successful_matings").calculate(simulation) == 1.0
    assert registry.get("population.mutation_events").calculate(simulation) == 3.0
    assert registry.get("population.reproduction_rate").calculate(simulation) == 0.1
    assert registry.get("population.female_alive").calculate(simulation) == 1.0
    assert registry.get("population.male_alive").calculate(simulation) == 1.0
    assert registry.get("agent.average_generation").calculate(simulation) == 0.5
    assert registry.get(
        "agent.average_reproductive_drive"
    ).calculate(simulation) == pytest.approx(0.3)


def test_reproduction_override_classification() -> None:
    assert classify_override(
        "phenotype.vision_radius.initial_minimum"
    ) == "initialization"
    assert classify_override(
        "phenotype.female_birth_probability"
    ) == "initialization"
    assert classify_override(
        "phenotype.vision_radius.mutation_probability"
    ) == "runtime"
    assert classify_override(
        "reproduction.maturity_age"
    ) == "runtime"
    assert classify_override(
        "mortality.old_age_death_probability"
    ) == "runtime"
