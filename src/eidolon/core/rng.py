"""Named RNG stream registry for deterministic simulation subsystems.

This module provides a centralized registry for named random number streams,
ensuring that adding new streams never changes the values of existing streams.
Each stream derives its seed from SHA-256(master_seed:stream_name).
"""

from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass


class RngStreamName:
    """Constants for all named RNG streams in the simulation.

    Stream names are constants to ensure consistency across the codebase.
    Adding a new stream never affects existing streams.
    """
    # Core simulation streams
    GENERAL = "general"              # General simulation randomness, wandering
    REPRODUCTION = "reproduction"    # Conception rolls
    MUTATION = "mutation"            # Trait recombination + mutations
    MORTALITY = "mortality"          # Survival/death probability rolls
    FLORA_SPREAD = "flora_spread"    # Flora spreading probability rolls
    FLORA_DEATH = "flora_death"      # Flora death probability rolls

    # Agent update ordering
    ORDER = "order"                  # Shuffling agent processing order each tick

    # Generation streams (used during world/agent initialization)
    WORLD_GEN = "world_gen"          # Perlin noise (via noise package - may not use this stream)
    FOOD_GEN = "food_gen"            # Initial food placement
    DECORATION_GEN = "decoration_gen"  # Initial decoration placement
    AGENT_GEN = "agent_gen"          # Initial agent placement

    @classmethod
    def all_streams(cls) -> list[str]:
        """Return all registered stream names in a fixed order."""
        return [
            cls.GENERAL,
            cls.REPRODUCTION,
            cls.MUTATION,
            cls.MORTALITY,
            cls.FLORA_SPREAD,
            cls.FLORA_DEATH,
            cls.ORDER,
            cls.WORLD_GEN,
            cls.FOOD_GEN,
            cls.DECORATION_GEN,
            cls.AGENT_GEN,
        ]


def _derive_seed(master_seed: int, stream_name: str) -> int:
    """Derive a stable 64-bit seed from master seed and stream name.

    Uses SHA-256 for cryptographic-quality seed derivation.
    The first 64 bits are used as the stream seed.
    """
    key = f"{master_seed}:{stream_name}".encode()
    hash_bytes = hashlib.sha256(key).digest()
    # Use first 8 bytes (64 bits) as seed
    return int.from_bytes(hash_bytes[:8], "big", signed=False)


@dataclass(slots=True)
class RngStreams:
    """Registry of named RNG streams for the simulation.

    Each subsystem draws only from its own named stream.
    Streams are saved in checkpoints by name for perfect reproducibility.
    """

    _streams: dict[str, random.Random]

    def __init__(self, seed: int):
        """Initialize all registered streams from a master seed."""
        self._streams = {}
        for name in RngStreamName.all_streams():
            stream_seed = _derive_seed(seed, name)
            self._streams[name] = random.Random(stream_seed)

    def get(self, name: str) -> random.Random:
        """Get the RNG stream for the given name."""
        if name not in self._streams:
            raise KeyError(f"Unknown RNG stream: {name}")
        return self._streams[name]

    def get_all_states(self) -> dict[str, object]:
        """Get the internal state of all streams for checkpointing."""
        return {name: rng.getstate() for name, rng in self._streams.items()}

    def set_all_states(self, states: dict[str, object]) -> None:
        """Restore all stream states from a checkpoint."""
        for name, state in states.items():
            if name in self._streams:
                self._streams[name].setstate(state)
            else:
                # Handle backwards compatibility - unknown stream in checkpoint
                rng = random.Random()
                rng.setstate(state)
                self._streams[name] = rng

    def __contains__(self, name: str) -> bool:
        return name in self._streams