# ADR-001: Named RNG Stream Registry

**Date:** 2026-12-19  
**Status:** Accepted  
**Author:** AI Agent  
**Related Tasks:** A-02

## Context

The simulation uses multiple independent random number streams to ensure that changes in one subsystem do not unnecessarily alter the random behavior of unrelated systems. Previously, streams were derived using fixed seed offsets (`seed + 4`, `seed + 5`, `seed + 6`, `seed + 7`) in the `Simulation` class. Generation streams used offsets `seed + 1`, `seed + 2`, `seed + 3`.

This approach had several problems:
1. Offsets 1-3 were used for generation but not clearly documented as reserved
2. Adding a new stream required picking a new offset, risking collisions
3. Stream names were implicit (magic numbers)
4. Agent update order within a tick was not explicitly defined, potentially giving early agents an unfair advantage

## Decision

Implement a centralized `RngStreams` registry in `src/eidolon/core/rng.py` that:
1. Defines all stream names as constants in `RngStreamName` class
2. Derives stream seeds using SHA-256(master_seed:stream_name) for cryptographic-quality independence
3. Provides `get(name)` method to access streams by name
4. Supports checkpointing via `get_all_states()` and `set_all_states()`
5. Includes an `ORDER` stream for shuffling agent processing order each tick

Stream names:
- `general` - General simulation randomness, wandering
- `reproduction` - Conception rolls
- `mutation` - Trait recombination + mutations
- `mortality` - Survival/death probability rolls
- `flora_spread` - Flora spreading probability rolls
- `order` - Shuffling agent processing order each tick
- `world_gen` - World generation (Perlin noise seed)
- `food_gen` - Initial food placement
- `decoration_gen` - Initial decoration placement
- `agent_gen` - Initial agent placement

## Consequences

### Positive
- Adding new streams never affects existing streams (seed derivation is deterministic per name)
- Stream names are explicit and self-documenting
- Checkpointing stores all streams by name, enabling perfect reproducibility
- Agent update order is now fair: sorted by ID, then shuffled with ORDER stream

### Negative
- This changes simulation output (behavior change)
- Requires regeneration of golden determinism tests (after A-03)
- Checkpoint schema version bumped to 6 (old checkpoints incompatible)

## Migration

- `Simulation` constructor now accepts `rng_streams: RngStreams | None` parameter
- Backward-compatibility properties (`random`, `reproduction_rng`, etc.) maintained for existing code
- `Checkpoint` now stores `rng_states: Dict[str, object]` instead of individual fields
- `build_initial_simulation` in `scenario.py` and `main.py` updated to use named streams
- Test files updated to use `RngStreams` and pass to `Simulation`

## Verification

Tests updated to use new API. Core agent/reproduction/starvation tests pass. Full test suite verification pending (slow tests run 200+ ticks).