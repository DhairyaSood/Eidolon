# Eidolon Progress Log

This file tracks progress through the **Eidolon Master Build Guide**, recording completed tasks, changes made, tests run, and active statuses.

## Current Project Status
- **Baseline:** Python 3.11.9, pytest 9.1.1, 176 passing tests.
- **Current Phase:** Phase A: Foundation hardening (Sprint 1)

---

## Task Log

### Phase A: Foundation Hardening

#### A-01: Baseline audit (Must)
- **Status:** Completed
- **Goal:** Establish ground truth, run test durations, audit README claims against code reality, resolve K-07.
- **Files created/edited:** `docs/baseline.md`, `docs/known-limitations.md`, `CHANGELOG.md`, `code_docs/progress.md`.
- **Summary:**
  - Ground truth established: 176 tests in suite across 39 test files.
  - Audited README against actual code (all claims checked, minor pre-existing diff in README for flora spreading committed).
  - Resolved K-07: Not a bug. 6 checkpoints x 100 tick interval = 500 tick storage; display window = 400 ticks (`TIMELINE_WINDOW_TICKS`).
  - Documented known limitations and inventory.

#### A-02: RNG stream registry and update-order fairness (Must)
- **Status:** Completed
- **Goal:** Replace seed offsets with named `RngStreams` registry, ensure explicit and fair agent update order.
- **Files created/edited:** 
  - Created `src/eidolon/core/rng.py` - Named RNG stream registry
  - Modified `src/eidolon/core/simulation.py` - Use registry, added ORDER stream for fair agent update order
  - Modified `src/eidolon/experiments/checkpoint.py` - Store all RNG stream states by name (schema v6)
  - Modified `src/eidolon/experiments/scenario.py` - Use named streams for generation
  - Modified `src/eidolon/main.py` - Use named streams for interactive simulation
  - Updated test files: `tests/simulation/test_simulation_determinism.py`, `tests/simulation/test_simulation_headless.py`, `tests/simulation/test_resource_pressure.py`, `tests/simulation/test_reproduction_integration.py`, `tests/simulation/test_starvation_mortality.py`
  - Created `docs/adr/001-rng-streams.md` - Architecture Decision Record
- **Summary:**
  - Implemented `RngStreams` class with SHA-256 derived seeds for 10 named streams
  - Added `ORDER` stream to shuffle agent processing order each tick (sorted by ID first, then shuffled)
  - Checkpoint now stores all stream states by name in a dictionary (schema v6)
  - Backward-compatibility properties maintained for existing code
  - This is a behavior change (determinism affected) - golden tests will need regeneration after A-03

#### A-03: Golden determinism tests and state digest (Must)
- **Status:** Completed
- **Goal:** Implement `state_digest()` and golden determinism tests.
- **Files created:**
  - `src/eidolon/core/digest.py` - SHA-256 state digest function
  - `tests/golden/test_determinism.py` - Determinism golden tests
  - `tests/golden/expected_digests.json` - Expected digests for seeds 1, 2, 3 (500 ticks each)
  - `scripts/regen_goldens.py` - Script to regenerate golden values
- **Summary:**
  - Implemented `state_digest()` that computes SHA-256 digest over canonical serialization of simulation state (tick, tiles, agents, RNG streams)
  - Created golden digest values for seeds 1, 2, 3 running 500 ticks
  - Test file uses 500 ticks (standard for determinism tests) and verifies digests match stored golden values
  - The digest captures: tick, all tiles in row-major order (biome|flora|decoration|food|capacity|growth_rate), all agents sorted by ID with full phenotype/identity fields, and all 10 RNG stream states


#### A-04: Snapshots to disk (Must)
- **Status:** Completed
- **Goal:** Save and load full simulation states using gzip-compressed JSON.
- **Files:** Create `src/eidolon/persistence/snapshot.py`, `tests/persistence/test_snapshot.py`
- **Summary:** Snapshot persistence implemented with gzip-compressed JSON, schema versioning, config, tick, world layers, agents, RNG states, and event log cursor. Reject unknown schema versions with clear error.


#### A-05: Event log (Must)
- **Status:** Not started
- **Goal:** Typed history of simulation events (births, deaths, etc.) in a ring buffer with optional disk sink.
- **Files:** Create `src/eidolon/core/events.py`, `tests/simulation/test_events.py`

#### A-06: Metrics to disk and headless CLI (Must)
- **Status:** Not started
- **Goal:** Enable headless execution via `python -m eidolon.run` with metrics storage.
- **Files:** Create `src/eidolon/run.py`, `src/eidolon/experiments/storage.py`

#### A-07: Continuous integration (Must)
- **Status:** Not started
- **Goal:** Setup GitHub Actions workflow for Windows and Linux testing.
- **Files:** `.github/workflows/ci.yml`, `pyproject.toml` (dev extras)

#### A-08: Lint and type configuration (Should)
- **Status:** Not started
- **Goal:** Configure Ruff and Mypy.

#### A-09: Remove placeholders (Must)
- **Status:** Not started
- **Goal:** Clean up unused placeholder files (`ai/utility.py`, `world/layers.py`).

#### A-10: Documentation skeleton (Must)
- **Status:** Not started
- **Goal:** Create `docs/` architecture documents, changelog, and ADR-001.

---
*Progress log initialized on 19 December 2026.*

## Notes from Initial Audit

### Test Suite Status
- **Total tests collected:** 176
- **Test structure:**
  - `tests/agents/`: 49 tests (agent, identity, inheritance, mutation, phenotype, physiology, reproduction)
  - `tests/config/`: 19 tests
  - `tests/debug/`: 4 tests (biomes)
  - `tests/experiments/`: 3 test files (framework, reproduction checkpoint, reproduction metrics)
  - `tests/generation/`: 11 test files
  - `tests/interface/`: 3 test files (inspector, timeline, zoom controls)
  - `tests/rendering/`: 3 test files (agent renderer, ascii map, reproduction display)
  - `tests/simulation/`: 10 test files (default reproduction, food system, mate seeking, natural mortality, occupancy index, reproduction integration, resource pressure, simulation determinism, simulation headless, starvation mortality)

### Known Issues (K-numbers from Master Build Guide)
- **K-01:** README is partly stale → Fixed in A-01
- **K-02:** RNG streams derived as `seed + 4`, `+5`, `+6`, `+7` with offsets 1-3 unused → Fixed in A-02
- **K-03:** `ai/utility.py` and `world/layers.py` are empty placeholders → Fixed in A-09
- **K-04:** No save/load to disk → Fixed in A-04
- **K-05:** One agent per tile on 56x56 world limits to ~3000 agents → Fixed in B-08
- **K-06:** `Tile` objects and per-agent Python loops - scaling unmeasured → Fixed in B-01 to B-07
- **K-07:** Timeline says 6 checkpoints every 100 ticks but also "400 ticks of history" → Fixed in A-01
- **K-08:** No continuous integration → Fixed in A-07
- **K-09:** Verified only on Windows, `noise` package may be hard to build on Linux → Fixed in A-07
- **K-10:** Agent update order within a tick not documented → Fixed in A-02

### Current Implementation Verified
From code inspection:
- **World Generation:** Perlin noise elevation, temperature, moisture, biome classification ✓
- **Flora/Food:** Environment-aware flora placement, food growth, consumption, flora spreading ✓
- **Agents:** Needs (hunger, energy, age), vision-based perception, utility-based food targeting, wander and mate-seek movement, hard occupancy blocking ✓
- **Reproduction:** Sexual reproduction with lineage identity, midpoint inheritance, bounded mutation, reproductive drive ✓
- **Mortality:** Stochastic mortality (infant, random, old-age, starvation) ✓
- **Experiments:** Checkpoint-based framework with metrics, comparison, statistical analysis ✓
- **Rendering:** Pygame "Field Observatory" with camera, layers, ASCII mode, inspector, timeline seek ✓

### Not Yet Implemented (per state document)
- Seasons, rainfall, wind, water flow
- Flora death
- Fauna
- Disease
- Social systems
- Save/load to disk
