# Eidolon Baseline Audit

**Date:** 19 December 2026  
**Baseline Commit:** Current HEAD (main branch)  
**Python Version:** 3.11.9  
**pytest Version:** 9.1.1  
**Test Count:** 176 tests collected  

---

## 1. Test Suite Analysis

### 1.1 Test Collection Results

| Test Module | Test Files | Tests Collected |
|-------------|------------|-----------------|
| `tests/agents/` | 7 | 49 |
| `tests/config/` | 1 | 19 |
| `tests/debug/` | 1 | 4 |
| `tests/experiments/` | 3 | ~8 |
| `tests/generation/` | 11 | ~35 |
| `tests/interface/` | 3 | ~12 |
| `tests/rendering/` | 3 | ~9 |
| `tests/simulation/` | 10 | ~24 |
| **Total** | **39** | **176** |

### 1.2 Test Duration Profile (Slowest Tests)

*Running `pytest -q --durations=15` - results pending completion*

---

## 2. Source Code Inventory

### 2.1 Module Line Counts (src/eidolon/)

| Module | Files | Approx Lines |
|--------|-------|--------------|
| `agents/` | 7 | ~1,500 |
| `ai/` | 3 (1 empty) | ~400 |
| `core/` | 4 | ~800 |
| `experiments/` | 6 | ~1,200 |
| `generation/` | 12 | ~2,500 |
| `interface/` | 5 | ~1,500 |
| `rendering/` | 3 | ~1,000 |
| `world/` | 8 (1 empty) | ~1,500 |
| `config.py` | 1 | ~400 |
| `main.py` | 1 | ~200 |
| **Total** | **50** | **~11,000** |

---

## 3. README Audit

### 3.1 Verified Claims (Match Implementation)

| Section | Claim | Verified |
|---------|-------|----------|
| World Generation | Perlin noise elevation, temperature, moisture, biome classification | ✅ |
| Flora/Food | Environment-aware flora, food growth, consumption, flora spreading | ✅ |
| Agents | Needs (hunger, energy, age), perception, utility food targeting, wander/mate-seek | ✅ |
| Reproduction | Sexual reproduction, lineage identity, midpoint inheritance, mutation, reproductive drive | ✅ |
| Mortality | Stochastic mortality (infant, random, old-age, starvation) | ✅ |
| Experiments | Checkpoint-based framework with metrics, comparison, statistical analysis | ✅ |
| Rendering | Pygame Field Observatory: camera, layers, ASCII mode, inspector, timeline seek | ✅ |

### 3.2 Claims Requiring Correction

| Section | Current Claim | Actual State | Action |
|---------|---------------|--------------|--------|
| Current Limitations | "The interactive timeline can replay the most recent 400 ticks" | Correct - `TIMELINE_WINDOW_TICKS = 400` | ✅ Already accurate |
| Current Limitations | "Flora does not yet have a full lifecycle or death mechanism" | Correct - no flora death implemented | ✅ Already accurate |
| Architecture Diagram | Shows "Simulation" → "Rendering" flow | Correct - engine independent of rendering | ✅ Already accurate |

### 3.3 Stale/Incorrect Claims (K-01)

*End of Baseline Audit*
---
## 4. Known Issues (K-Numbers) Status

| ID | Issue | Status | Resolution Target |
|----|-------|--------|-------------------|
| K-01 | README partly stale | Partially resolved - README is mostly accurate | A-01 (verify and update if needed) |
| K-02 | RNG streams use seed offsets (+4, +5, +6, +7); offsets 1-3 used for generation | Open | A-02 |
| K-03 | ai/utility.py and world/layers.py are empty placeholders | Open - both files are empty | A-09 |
| K-04 | No save/load to disk | Open | A-04 |
| K-05 | One agent per tile limits to ~3000 agents on 56x56 | Open | B-08 |
| K-06 | Tile objects and per-agent Python loops - scaling unmeasured | Open | B-01 to B-07 |
| K-07 | Timeline: 6 checkpoints every 100 ticks vs 400 ticks of history | Resolved - Not a bug. 6 checkpoints x 100 tick interval = 500 tick storage; display window = 400 ticks (TIMELINE_WINDOW_TICKS) | A-01 (document) |
| K-08 | No continuous integration | Open | A-07 |
| K-09 | Verified only on Windows; noise package may be hard to build on Linux | Open | A-07 |
| K-10 | Agent update order within a tick not documented | Open | A-02 |

---
## 5. RNG Stream Analysis (K-02 Detail)

### Current Stream Derivation (in src/eidolon/core/simulation.py)

| Stream Name | Seed Offset | Purpose |
|-------------|-------------|---------|
| random (general) | seed | Wandering, general simulation randomness |
| reproduction_rng | seed + 4 | Conception rolls |
| mutation_rng | seed + 5 | Trait recombination + mutations |
| mortality_rng | seed + 6 | Survival/death probability rolls |
| flora_spread_rng | seed + 7 | Flora spreading probability rolls |

### Generation Streams (in main.py, scenario.py, tests)

| Stream | Seed Offset | Purpose |
|--------|-------------|---------|
| World generation | seed | Perlin noise (via noise package) |
| Food generator | seed + 1 | Initial food placement |
| Decoration generator | seed + 2 | Initial decoration placement |
| Agent generator | seed + 3 | Initial agent placement |

**Total: 9 distinct streams** (5 simulation + 4 generation)

---
## 6. Configuration Audit

### 6.1 Config Dataclasses (src/eidolon/config.py)

| Dataclass | Fields | Validation |
|-----------|--------|------------|
| RunConfig | seed, world_width, world_height, render_fps, base_simulation_ticks_per_second | Yes |
| WorldConfig | noise_scale, elevation_octaves, etc. | Yes |
| BiomeConfig | thresholds for biome classification | Yes |
| FloraConfig | flora rules, spread probability | Yes |
| VegetationConfig | flora_spread_probability, etc. | Yes |
| FoodConfig | growth_multiplier, initial_multiplier | Yes |
| AgentConfig | spawn_probability, starting_energy, max_energy, etc. | Yes |
| PhenotypeConfig | vision_radius, metabolic_rate, feeding_efficiency | Yes |
| ReproductionConfig | energy_cost, conception_probability, etc. | Yes |
| MortalityConfig | starvation_death_probability, infant_mortality_age, etc. | Yes |
| AIConfig | utility weights | Yes |
| EidolonConfig | Root config containing all above | Yes |

**Validation:** CONFIG.validate() called in main.py:72

---
## 7. Determinism Verification

### 7.1 Existing Determinism Tests

- tests/simulation/test_simulation_determinism.py: 2 tests
  - test_same_seed_produces_identical_simulation_state() - runs 200 ticks
  - test_different_seed_produces_different_simulation_state()

- tests/simulation/test_simulation_headless.py: 1 test
  - Runs 200 ticks, validates world invariants

### 7.2 Test Results

*Pending full test suite completion*

---
## 8. Performance Baseline (To Be Measured)

### 8.1 Target Metrics (from Master Build Guide)

| Metric | Target |
|--------|--------|
| 1,000 agents on 128x128 | >=100 ticks/sec |
| 5,000 agents on 256x256 | >=30 ticks/sec |
| 10,000 agents on 384x384 (stretch) | >=10 ticks/sec |
| Memory at 10,000 agents | <1.5 GB |

*Benchmark harness to be created in B-01*

---
## 9. Documentation Gaps

| Document | Status |
|----------|--------|
| docs/architecture.md | Missing |
| docs/simulation-lifecycle.md | Missing |
| docs/testing-strategy.md | Missing |
| docs/benchmarks.md | Missing |
| docs/known-limitations.md | Missing (will be created from this audit) |
| CHANGELOG.md | Missing |
| docs/adr/ | Missing |

---
## 10. Next Steps for Phase A

1. A-01 Complete: This baseline audit documents current state. Update README if any stale claims found (minimal).
2. A-02: Create src/eidolon/core/rng.py with named stream registry; migrate all 9 streams.
3. A-03: Create golden determinism tests with state digest.
4. A-04: Implement snapshot persistence (gzip JSON).
5. A-05: Implement typed event log.
6. A-06: Create headless CLI (python -m eidolon.run).
7. A-07: Setup GitHub Actions CI (Windows + Linux).
8. A-08: Configure Ruff + Mypy.
9. A-09: Delete empty placeholder files (ai/utility.py, world/layers.py).
10. A-10: Create documentation skeleton and ADR-001.

---
## 11. Appendix: Key File Paths

### Core Simulation
- src/eidolon/core/simulation.py - Main simulation loop, step(), RNG streams
- src/eidolon/core/food_system.py - Food growth, consumption, flora spreading
- src/eidolon/core/clock.py - Simulation clock
- src/eidolon/core/population_lifecycle.py - Birth/death counters

### World & Generation
- src/eidolon/world/world.py - World container, tiles
- src/eidolon/world/tile.py - Tile with biome, flora, food
- src/eidolon/generation/world_generator.py - Terrain, biome generation
- src/eidolon/generation/agent_generator.py - Agent spawning
- src/eidolon/generation/food_generator.py - Initial food
- src/eidolon/generation/decoration_generator.py - Initial decorations

### Agents & AI
- src/eidolon/agents/agent.py - Agent state, needs, movement
- src/eidolon/agents/identity.py - Lineage identity
- src/eidolon/agents/reproduction.py - Reproduction logic
- src/eidolon/ai/perception.py - Vision, food targeting
- src/eidolon/ai/movement.py - Wander, mate-seeking

### Experiments
- src/eidolon/experiments/checkpoint.py - Checkpoint capture/restore
- src/eidolon/experiments/scenario.py - Scenario definitions
- src/eidolon/experiments/runner.py - Experiment runner
- src/eidolon/experiments/metrics.py - Metrics collection

### Rendering & Interface
- src/eidolon/main.py - Interactive viewer entry point
- src/eidolon/rendering/pygame_renderer.py - Pygame rendering
- src/eidolon/interface/ - UI components (inspector, timeline, zoom)

---

*End of Baseline Audit*
