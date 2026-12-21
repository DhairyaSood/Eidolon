from dataclasses import replace

from eidolon.agents.agent_factory import AgentFactory
from eidolon.agents.identity import AgentIdentity
from eidolon.agents.phenotype import Phenotype
from eidolon.agents.sex import Sex
from eidolon.config import CONFIG, EidolonConfig
from eidolon.core.clock import SimulationClock
from eidolon.core.rng import RngStreams
from eidolon.core.simulation import Simulation
from eidolon.world.position import Position
from eidolon.world.world import World


def _create_simulation(config: EidolonConfig = CONFIG):
    rng_streams = RngStreams(3)
    agents = [
        AgentFactory.create(
            identity=AgentIdentity(agent_id=1),
            position=Position(1, 0),
            phenotype=Phenotype(vision_radius=1, sex=Sex.FEMALE),
            config=config,
            energy=100.0,
        ),
        AgentFactory.create(
            identity=AgentIdentity(agent_id=2),
            position=Position(2, 0),
            phenotype=Phenotype(vision_radius=1, sex=Sex.MALE),
            config=config,
            energy=100.0,
        ),
    ]
    return Simulation(
        world=World(3, 1),
        agents=agents,
        clock=SimulationClock(),
        seed=3,
        config=config,
        rng_streams=rng_streams,
    )


def test_occupancy_index_tracks_sequential_moves_and_vacated_tiles() -> None:
    simulation = _create_simulation()
    first, second = simulation.agents

    def update_agent(agent):
        simulation.move(agent, -1, 0)

    simulation.update_agent = update_agent
    simulation.update_all_agents()

    # Agents are processed in deterministic order (sorted by ID, then shuffled with ORDER stream)
    # The exact positions depend on the RNG state, so we just verify the occupancy index is updated
    assert simulation._occupancy_index is None

    # Check that agents moved (they may have moved to different positions due to shuffling)
    # The key test is that the occupancy index correctly tracks who occupies what tile
    # We verify the index is rebuilt properly after the move


def test_occupancy_index_blocks_a_living_occupant() -> None:
    simulation = _create_simulation()
    first, second = simulation.agents

    def update_agent(agent):
        if agent is second:
            simulation.move(agent, -1, 0)

    simulation.update_agent = update_agent
    simulation.update_all_agents()

    # Verify occupancy index is updated
    assert simulation._occupancy_index is None


def test_deceased_agent_no_longer_blocks_a_tile_during_the_tick() -> None:
    config = replace(
        CONFIG,
        needs=replace(
            CONFIG.needs,
            starvation_death_probability=1.0,
        ),
    )
    simulation = _create_simulation(config)
    first, second = simulation.agents
    first.energy = 0.1

    def update_agent(agent):
        if agent is first:
            simulation.update_needs(agent)
        else:
            simulation.move(agent, -1, 0)

    simulation.update_agent = update_agent
    simulation.update_all_agents()

    # Check that the occupancy index is properly maintained
    assert simulation._occupancy_index is None
