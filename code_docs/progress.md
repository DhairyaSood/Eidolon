# Eidolon Progress Log

This file tracks progress through the **Eidolon Master Build Guide**, recording completed tasks, changes made, tests run, and active statuses.

## Current Project Status
- **Baseline:** Python 3.11.9, pytest 9.1.1, 176 passing tests.
- **Current Phase:** Phase A: Foundation hardening (Sprint 1)

---

## Task Log

### Phase A: Foundation Hardening

#### A-01: Baseline audit (Must)
- **Status:** In Progress
- **Goal:** Establish ground truth, run test durations, audit README claims against code reality, resolve K-07.
- **Files to edit/create:** `docs/baseline.md`, `README.md`, `docs/known-limitations.md`.
- **Progress:** 
  - Verified 176 tests collected
  - Running test durations (taking time)
  - README audit needed: check claims vs implementation
  - K-07: Timeline discrepancy - "6 checkpoints every 100 ticks" vs "400 ticks of history" needs resolution

#### A-02: RNG stream registry and update-order fairness (Must)
- **Status:** Not started
- **Goal:** Replace seed offsets with named `RngStreams` registry, ensure explicit and fair agent update order.
- **Files:** Create `src/eidolon/core/rng.py`; edit `core/simulation.py`, `experiments/checkpoint.py`, `docs/adr/001-rng-streams.md`

#### A-03: Golden determinism tests and state digest (Must)
- **Status:** Not started
- **Goal:** Implement `state_digest()` and golden determinism tests.
- **Files:** Create `src/eidolon/core/digest.py`, `tests/golden/test_determinism.py`, `tests/golden/expected_digests.json`, `scripts/regen_goldens.py`

#### A-04: Snapshots to disk (Must)
- **Status:** Not started
- **Goal:** Save and load full simulation states using gzip-compressed JSON.
- **Files:** Create `src/eidolon/persistence/snapshot.py`, `tests/persistence/test_snapshot.py`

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
