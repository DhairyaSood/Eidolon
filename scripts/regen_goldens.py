#!/usr/bin/env python3
"""Regenerate golden digest values for deterministic testing.

Usage: python scripts/regen_goldens.py --confirm
"""
import argparse
import json
import sys


sys.path.insert(0, ".")

from eidolon.core.clock import SimulationClock
from eidolon.core.digest import state_digest
from eidolon.core.rng import RngStreamName, RngStreams
from eidolon.core.simulation import Simulation
from eidolon.generation.agent_generator import AgentGenerator
from eidolon.generation.decoration_generator import DecorationGenerator
from eidolon.generation.food_generator import FoodGenerator
from eidolon.generation.world_generator import WorldGenerator


EXPECTED_DIGESTS_FILE = "tests/golden/expected_digests.json"
SEEDS = [1, 2, 3]
TICKS = 500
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


def main():
    parser = argparse.ArgumentParser(description="Regenerate golden digest values")
    parser.add_argument("--confirm", action="store_true", help="Confirm regeneration")
    args = parser.parse_args()

    if not args.confirm:
        print("This will regenerate golden digest values.")
        print("Run with --confirm to proceed.")
        return 1

    print(f"Running {TICKS} ticks for seeds {SEEDS}...")
    digests = {}
    
    for seed in SEEDS:
        print(f"  Seed {seed}...", end=" ", flush=True)
        sim = create_simulation(seed)
        for _ in range(TICKS):
            sim.step()
        digest = state_digest(sim)
        digests[str(seed)] = digest
        print(f" {digest[:16]}...")

    with open(EXPECTED_DIGESTS_FILE, "w") as f:
        json.dump(digests, f, indent=2)
    
    print(f"\nGolden digests written to {EXPECTED_DIGESTS_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())