from eidolon.agents.agent_factory import AgentFactory
from eidolon.agents.identity import AgentIdentity
from eidolon.agents.phenotype import Phenotype
from eidolon.agents.sex import Sex
from eidolon.config import CONFIG
from eidolon.core.clock import SimulationClock
from eidolon.core.simulation import Simulation
from eidolon.interface.snapshot_view import build_snapshot_view, SnapshotView
from eidolon.world.position import Position
from eidolon.world.world import World


def _build_sim() -> Simulation:
    agents = [
        AgentFactory.create(
            identity=AgentIdentity(agent_id=1, birth_tick=3, generation=0),
            position=Position(1, 2),
            phenotype=Phenotype(vision_radius=4, sex=Sex.FEMALE),
            config=CONFIG,
            energy=50.0,
            hunger=10.0,
            age=5,
            alive=True,
        ),
        AgentFactory.create(
            identity=AgentIdentity(agent_id=2, birth_tick=7, generation=0),
            position=Position(3, 1),
            phenotype=Phenotype(vision_radius=3, sex=Sex.MALE),
            config=CONFIG,
            energy=80.0,
            hunger=5.0,
            age=12,
            alive=True,
        ),
    ]
    sim = Simulation(
        world=World(8, 8),
        agents=agents,
        clock=SimulationClock(),
        seed=42,
        config=CONFIG,
    )
    sim.world.tiles[2][3].food = 7.5
    sim.world.tiles[5][5].flora = type('Flora', (), {})()  # placeholder - use BUSH later
    sim.clock.tick = 42
    sim.population_lifecycle.births = 3
    return sim


def test_snapshot_view_captures_tick_and_births():
    view = build_snapshot_view(_build_sim())
    assert view.clock.tick == 42
    assert view.population_lifecycle.births == 3
    assert view.seed == CONFIG.run.seed
    assert view.world.width == 8
    assert view.world.height == 8


def test_snapshot_view_captures_agent_state():
    view = build_snapshot_view(_build_sim())
    by_id = {agent.id: agent for agent in view.agents}
    assert set(by_id) == {1, 2}
    agent = by_id[1]
    assert agent.position.x == 1
    assert agent.position.y == 2
    assert agent.energy == 50.0
    assert agent.hunger == 10.0
    assert agent.age == 5
    assert agent.alive is True
    # sex is inside phenotype
    assert agent.phenotype.sex.value == "female"
    assert agent.phenotype.vision_radius == 4
    assert agent.identity.birth_tick == 3
    assert agent.identity.generation == 0
    assert agent.identity.parent_ids == ()


def test_snapshot_view_captures_food_and_flora():
    view = build_snapshot_view(_build_sim())
    # Simulation-shaped world uses tiles list of lists
    assert view.world.tiles[2][3].food == 7.5
    assert view.world.tiles[5][5].flora is not None


def test_snapshot_view_is_independent_of_later_mutations():
    sim = _build_sim()
    view = build_snapshot_view(sim)
    
    # Mutate live sim
    for agent in sim.agents:
        agent.energy = 999.0
    sim.world.tiles[2][3].food = 123.0
    
    # Snapshot should be unaffected
    assert view.agents[0].energy == 50.0
    assert view.world.tiles[2][3].food == 7.5
    assert view.clock.tick == 42


def test_snapshot_view_is_simulation_shaped():
    view = build_snapshot_view(_build_sim())
    # Verify it has all attributes the renderer/inspector expect
    assert hasattr(view, 'world')
    assert hasattr(view, 'agents')
    assert hasattr(view, 'clock')
    assert hasattr(view, 'population_lifecycle')
    assert hasattr(view, 'config')
    assert hasattr(view, 'seed')
    # world wrapper
    assert hasattr(view.world, 'tiles')
    assert hasattr(view.world, 'width')
    assert hasattr(view.world, 'height')
    # agent fields
    agent = view.agents[0]
    assert hasattr(agent, 'id')
    assert hasattr(agent, 'position')
    assert hasattr(agent, 'alive')
    assert hasattr(agent, 'energy')
    assert hasattr(agent, 'hunger')
    assert hasattr(agent, 'age')
    assert hasattr(agent, 'phenotype')
    assert hasattr(agent, 'identity')