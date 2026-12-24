from eidolon.agents.agent_factory import AgentFactory
from eidolon.agents.identity import AgentIdentity
from eidolon.agents.phenotype import Phenotype
from eidolon.agents.sex import Sex
from eidolon.config import CONFIG
from eidolon.core.clock import SimulationClock
from eidolon.core.simulation import Simulation
from eidolon.interface.sim_process import SimProcess
from eidolon.interface.snapshot_view import build_snapshot_view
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
    sim.world.tiles[3][2].food = 7.5
    return sim


def _started_process() -> SimProcess:
    sim = _build_sim()
    proc = SimProcess(
        world=sim.world,
        agents=list(sim.agents),
        seed=42,
        config=sim.config,
    )
    proc.start()
    return proc


def test_sim_process_advance_matches_live_simulation():
    proc = _started_process()
    try:
        snapshot = proc.advance(12)
        assert snapshot.clock.tick == 12

        live = _build_sim()
        for _ in range(12):
            live.step()
        expected = build_snapshot_view(live)

        assert snapshot.clock.tick == expected.clock.tick
        assert snapshot.population_lifecycle.births == expected.population_lifecycle.births
        assert [a.id for a in snapshot.agents] == [a.id for a in expected.agents]
        for got, want in zip(snapshot.agents, expected.agents):
            assert got.id == want.id
            assert got.position.x == want.position.x and got.position.y == want.position.y
            assert got.energy == want.energy
            assert got.alive == want.alive
    finally:
        proc.stop()
    assert not proc.is_alive


def test_sim_process_pause_freezes_progress():
    proc = _started_process()
    try:
        proc.advance(6)
        proc.pause()
        snapshot = proc.advance(10)
        assert snapshot.clock.tick == 6

        proc.resume()
        snapshot = proc.advance(4)
        assert snapshot.clock.tick == 10
    finally:
        proc.stop()
    assert not proc.is_alive


def test_sim_process_inspect_agent():
    proc = _started_process()
    try:
        snapshot = proc.advance(3)
        assert snapshot.agents, "expected at least one agent"

        info = proc.inspect_agent(snapshot.agents[0].id)
        assert info is not None
        assert info["id"] == snapshot.agents[0].id
        assert info["alive"] is True

        assert proc.inspect_agent(999999) is None
    finally:
        proc.stop()
    assert not proc.is_alive


def test_sim_process_run_reproduction_pass():
    proc = _started_process()
    try:
        proc.advance(4)
        result = proc.run_reproduction_pass()
        assert result is not None
        assert result.successful_births >= 0
        assert result.attempted_pairs >= 0
        # A snapshot is produced alongside the reproduction result.
        assert proc.read_snapshot() is not None
    finally:
        proc.stop()
    assert not proc.is_alive


def test_sim_process_stop_is_idempotent():
    proc = _started_process()
    proc.stop()
    proc.stop()  # stopping an already-stopped process must not raise
    assert not proc.is_alive