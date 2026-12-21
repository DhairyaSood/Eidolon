"""Canonical state digest for deterministic simulation verification.

Provides a SHA-256 digest over a canonical serialization of the entire
simulation state, suitable for golden tests and regression detection.
"""

from __future__ import annotations

import hashlib
from typing import Any

from eidolon.core.simulation import Simulation
from eidolon.world.position import Position
from eidolon.world.tile import Tile


def _float_to_hex(f: float) -> str:
    """Convert float to deterministic hex representation."""
    return f.hex()


def _serialize_rng_state(state: Any) -> str:
    """Serialize RNG state deterministically."""
    if state is None:
        return "None"
    return str(state)

def state_digest(simulation: Simulation) -> str:
    """Compute a SHA-256 digest of the complete simulation state."""
    hasher = hashlib.sha256()
    # Include tick
    hasher.update(str(simulation.clock.tick).encode())
    # Include next_agent_id
    hasher.update(f"next_id:{simulation.next_agent_id};".encode())
    # Include population lifecycle state
    l = simulation.population_lifecycle
    hasher.update(f"births:{l.births};".encode())
    hasher.update(f"reproduction_attempts:{l.reproduction_attempts};".encode())
    hasher.update(f"successful_matings:{l.successful_matings};".encode())
    hasher.update(f"mutation_events:{l.mutation_events};".encode())
    # Include world tiles
    for row in simulation.world.tiles:
        for tile in row:
            biome = tile.biome.name if tile.biome else "NONE"
            flora = tile.flora.name if tile.flora else "NONE"
            deco = tile.decoration.name if tile.decoration else "NONE"
            hasher.update(f"{biome}|{flora}|{deco}|".encode())
            hasher.update(_float_to_hex(tile.food).encode())
            hasher.update(b"|")
            hasher.update(_float_to_hex(tile.food_capacity).encode())
            hasher.update(b"|")
            hasher.update(_float_to_hex(tile.food_growth_rate).encode())
            hasher.update(b";")
    # Include agents (sorted by ID for determinism)
    for agent in sorted(simulation.agents, key=lambda a: a.id):
        hasher.update(f"{agent.id}|{agent.position.x}|{agent.position.y}|".encode())
        hasher.update(_float_to_hex(agent.hunger).encode())
        hasher.update(b"|")
        hasher.update(_float_to_hex(agent.energy).encode())
        hasher.update(f"|{int(agent.alive)}|{agent.age}|{agent.reproductive_drive}|".encode())
        hasher.update(f"{agent.last_reproduction_tick or 'NONE'}|".encode())
        hasher.update(f"{agent.phenotype.vision_radius}|".encode())
        hasher.update(_float_to_hex(agent.phenotype.metabolic_rate).encode())
        hasher.update(b"|")
        hasher.update(_float_to_hex(agent.phenotype.feeding_efficiency).encode())
        hasher.update(f"|{agent.phenotype.sex.name}|{agent.identity.generation}|".encode())
        hasher.update(f"{agent.identity.birth_tick}|{','.join(map(str, agent.identity.parent_ids))};".encode())
    # Include RNG stream states
    from eidolon.core.rng import RngStreamName
    for name in RngStreamName.all_streams():
        state_str = _serialize_rng_state(simulation.rng_streams.get(name).getstate())
        hasher.update(f"{name}:{state_str};".encode())
    return hasher.hexdigest()