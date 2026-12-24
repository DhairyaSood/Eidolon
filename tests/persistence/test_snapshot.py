"""Tests for snapshot persistence (A-04)."""

import gzip
import json
import os
import sys
import tempfile


sys.path.insert(0, ".")

import pytest

from eidolon.core.clock import SimulationClock
from eidolon.core.digest import state_digest
from eidolon.core.rng import RngStreamName, RngStreams
from eidolon.core.simulation import Simulation
from eidolon.generation.agent_generator import AgentGenerator
from eidolon.generation.decoration_generator import DecorationGenerator
from eidolon.generation.food_generator import FoodGenerator
from eidolon.generation.world_generator import WorldGenerator
from eidolon.persistence.snapshot import (
    SNAPSHOT_SCHEMA_VERSION,
    load_snapshot,
    save_snapshot,
)


WORLD_WIDTH = 60
WORLD_HEIGHT = 40
AGENT_SPAWN_PROBABILITY = 0.01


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


def test_round_trip_preserves_state_digest():
    """Round-trip save/load must produce identical state digest."""
    seed = 42
    sim = create_simulation(seed)
    for _ in range(100):
        sim.step()

    original_digest = state_digest(sim)

    with tempfile.TemporaryDirectory() as tmpdir:
        snapshot_path = os.path.join(tmpdir, "snapshot.json.gz")
        save_snapshot(sim, snapshot_path)
        loaded = load_snapshot(snapshot_path)

    loaded_digest = state_digest(loaded)
    assert loaded_digest == original_digest


def test_continuing_loaded_sim_matches_uninterrupted_run():
    """Continuing a loaded sim from checkpoint must match an uninterrupted run."""
    seed = 7
    total_ticks = 250

    # Run uninterrupted
    uninterrupted = create_simulation(seed)
    for _ in range(total_ticks):
        uninterrupted.step()
    uninterrupted_digest = state_digest(uninterrupted)

    # Run to 100, save, load, run remaining 150
    partial = create_simulation(seed)
    for _ in range(100):
        partial.step()

    with tempfile.TemporaryDirectory() as tmpdir:
        snapshot_path = os.path.join(tmpdir, "snapshot.json.gz")
        save_snapshot(partial, snapshot_path)
        loaded = load_snapshot(snapshot_path)

    for _ in range(150):
        loaded.step()

    loaded_digest = state_digest(loaded)
    assert loaded_digest == uninterrupted_digest


def test_corrupt_file_raises_clear_error():
    """Loading a corrupt gzip/JSON file must raise a clear error."""
    with tempfile.TemporaryDirectory() as tmpdir:
        corrupt_path = os.path.join(tmpdir, "corrupt.json.gz")
        with open(corrupt_path, "wb") as f:
            f.write(b"not valid gzip data at all")

        with pytest.raises((OSError, EOFError, gzip.BadGzipFile)):
            load_snapshot(corrupt_path)


def test_unknown_schema_version_rejected():
    """Loading a snapshot with an unknown schema version must raise ValueError."""
    with tempfile.TemporaryDirectory() as tmpdir:
        bad_path = os.path.join(tmpdir, "bad_schema.json.gz")
        bad_data = {
            "schema_version": 999,
            "config": {},
            "tick": 0,
            "world": {"width": 10, "height": 10, "tiles": []},
            "agents": [],
            "rng_states": {},
            "next_agent_id": 1,
            "population_lifecycle": {
                "initial_population": 0,
                "births": 0,
                "reproduction_attempts": 0,
                "successful_matings": 0,
                "mutation_events": 0,
            },
        }
        with gzip.open(bad_path, "wt", encoding="utf-8") as f:
            json.dump(bad_data, f)

        with pytest.raises(ValueError, match="Unsupported snapshot schema version"):
            load_snapshot(bad_path)


def test_missing_file_raises_file_not_found():
    """Loading a non-existent file must raise FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        load_snapshot("/nonexistent/path/snapshot.json.gz")


def test_snapshot_schema_version_constant():
    """SNAPSHOT_SCHEMA_VERSION must be defined."""
    assert SNAPSHOT_SCHEMA_VERSION == 1
