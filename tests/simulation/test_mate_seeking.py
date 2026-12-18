from dataclasses import replace

from eidolon.agents.agent import Agent
from eidolon.agents.agent_factory import AgentFactory
from eidolon.agents.identity import AgentIdentity
from eidolon.agents.phenotype import Phenotype
from eidolon.agents.sex import Sex
from eidolon.config import CONFIG, EidolonConfig
from eidolon.core.clock import SimulationClock
from eidolon.core.simulation import Simulation
from eidolon.world.position import Position
from eidolon.world.world import World


def _ready_agent(
    agent_id: int,
    position: Position,
    sex: Sex,
    config: EidolonConfig,
) -> Agent:
    return AgentFactory.create(
        identity=AgentIdentity(agent_id=agent_id),
        position=position,
        phenotype=Phenotype(
            vision_radius=2,
            sex=sex,
        ),
        config=config,
        energy=100.0,
        hunger=0.0,
        age=100,
        reproductive_drive=1.0,
    )


def test_ready_agent_sometimes_moves_toward_nearest_viable_mate() -> None:
    config = replace(
        CONFIG,
        reproduction=replace(
            CONFIG.reproduction,
            mate_seeking_probability=1.0,
        ),
    )
    female = _ready_agent(
        1,
        Position(1, 1),
        Sex.FEMALE,
        config,
    )
    farther_male = _ready_agent(
        2,
        Position(1, 8),
        Sex.MALE,
        config,
    )
    nearer_male = _ready_agent(
        3,
        Position(5, 1),
        Sex.MALE,
        config,
    )
    simulation = Simulation(
        world=World(10, 10),
        agents=[female, farther_male, nearer_male],
        clock=SimulationClock(),
        seed=123,
        config=config,
    )
    simulation._occupancy_index = {
        agent.position: [agent]
        for agent in simulation.agents
    }

    simulation.update_agent(female)
    assert female.position == Position(2, 1)


def test_agent_does_not_seek_when_probability_is_zero() -> None:
    config = replace(
        CONFIG,
        reproduction=replace(
            CONFIG.reproduction,
            mate_seeking_probability=0.0,
        ),
    )
    female = _ready_agent(
        1,
        Position(1, 1),
        Sex.FEMALE,
        config,
    )
    male = _ready_agent(
        2,
        Position(5, 5),
        Sex.MALE,
        config,
    )
    simulation = Simulation(
        world=World(10, 10),
        agents=[female, male],
        clock=SimulationClock(),
        seed=123,
        config=config,
    )

    assert not simulation.seek_mate(female)
    assert female.position == Position(1, 1)
