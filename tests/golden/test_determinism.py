import json
import sys
import pytest
sys.path.insert(0, ".")

from eidolon.core.digest import state_digest
from eidolon.core.rng import RngStreams, RngStreamName
from eidolon.core.clock import SimulationClock
from eidolon.core.simulation import Simulation
from eidolon.generation.agent_generator import AgentGenerator
from eidolon.generation.decoration_generator import DecorationGenerator
from eidolon.generation.food_generator import FoodGenerator
from eidolon.generation.world_generator import WorldGenerator

EXPECTED_DIGESTS_FILE = "tests/golden/expected_digests.json"

WORLD_WIDTH = 60
WORLD_HEIGHT = 40
AGENT_SPAWN_PROBABILITY = 0.01
TOTAL_TICKS = 500


def create_simulation(seed: int) -> Simulation:
    rng_streams = RngStreams(seed)

    world = WorldGenerator(seed).generate_world(
        WORLD_WIDTH,
        WORLD_HEIGHT,
    )

    FoodGenerator(
        rng_streams.get(RngStreamName.FOOD_GEN)
    ).populate(world)

    DecorationGenerator(
        rng_streams.get(RngStreamName.DECORATION_GEN)
    ).populate(world)

    agents = AgentGenerator(
        rng_streams.get(RngStreamName.AGENT_GEN)
    ).populate(
        world,
        agent_spawn_probability=AGENT_SPAWN_PROBABILITY,
    )

    return Simulation(
        world=world,
        agents=agents,
        clock=SimulationClock(),
        seed=seed,
        rng_streams=rng_streams,
    )


def test_determinism_golden_digest():
    with open(EXPECTED_DIGESTS_FILE, "r") as f:
        expected_digests = json.load(f)

    seeds = [1, 2, 3]
    for seed in seeds:
        simulation = create_simulation(seed)
        for _ in range(TOTAL_TICKS):
            simulation.step()
        digest = state_digest(simulation)
        
        seed_key = str(seed)
        assert digest == expected_digests[seed_key], f"Digest mismatch for seed {seed}"

def test_checkpoint_restoration_preserves_digest():
    """Verify that checkpoint round-trip preserves state digest."""
    seed = 1
    
    # Run uninterrupted to 500 ticks
    uninterrupted = create_simulation(seed)
    for _ in range(TOTAL_TICKS):
        uninterrupted.step()
    final_digest = state_digest(uninterrupted)
    
    # Run to 100, checkpoint, restore, continue to 500
    simulation = create_simulation(seed)
    for _ in range(100):
        simulation.step()
    
    from eidolon.experiments.checkpoint import Checkpoint
    checkpoint = Checkpoint.capture(simulation, scenario_id="test", config_fingerprint="test")
    
    restored = checkpoint.restore(simulation.config)
    for _ in range(400):  # 100 + 400 = 500
        restored.step()
    
    # Restored simulation should match uninterrupted digest at same tick
    assert state_digest(restored) == final_digest
