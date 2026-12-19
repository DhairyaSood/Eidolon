# Eidolon — Current Project State

> Generated from direct inspection of the source tree. This document reflects the
> code as checked out, not the README or earlier documentation. Where the README
> disagreed with the source, the source was treated as authoritative.

Last verified: after the config-defaults alignment and flora-spreading changes
described in §14. Python 3.11.9, pytest 9.1.1, Windows.

---

## 1. What Eidolon currently is

Eidolon is a deterministic, seeded, grid-based world simulation with a Pygame
observatory UI. It is not asset-driven and not a game loop in the usual sense:
the simulation is a pure headless core (`src/eidolon/core/simulation.py`) that the
renderer polls, and every stochastic subsystem draws from its own named RNG
stream so runs are reproducible.

Currently implemented, end to end:

- Procedural world generation (elevation → temperature → moisture → biomes)
- Rule-based flora and decoration placement driven by continuous suitability
- A runtime vegetation system: food growth, consumption, and **flora spreading
  to neighbouring suitable tiles** (added most recently, see §6.3)
- Autonomous agents with needs (hunger/energy/age), perception, utility-based
  food targeting, wander/mate-seek movement, and hard occupancy blocking
- Sexual reproduction with lineage identity, midpoint inheritance, bounded
  mutation, probabilistic conception, and reproductive drive
- Stochastic mortality (background, infant, old-age, starvation)
- A checkpoint-based experiment framework with metric sampling, run
  comparison, statistical analysis, and CLI experiment definitions
- An interactive "Field Observatory" renderer with camera, map layers, ASCII
  mode, inspector, timeline seek (checkpoint replay), and manual birth passes

Not implemented (verified absent from the source): seasons, wind/rainfall,
water flow, flora death/lifecycle, fauna food chains, disease, social systems,
save/load to disk.

---

## 2. Toolchain and project metadata

From `pyproject.toml`:

| Item | Value |
|---|---|
| Package | `eidolon` 0.1.0 |
| Python | `>=3.11` |
| Runtime deps | `noise==1.2.2`, `pygame` |
| Dev deps | `pytest>=8.0` |
| Layout | src-layout (`[tool.setuptools] package-dir = {"": "src"}`) |
| pytest config | `rootdir` + `configfile: pyproject.toml` (no custom flags) |

Install and run:

```
pip install -e .
python src/eidolon/main.py            # interactive observatory
python experiments/run.py food_growth # headless experiment
python experiments/run.py independent_replication
python -m pytest                      # full suite (176 tests)
```

---

## 3. Repository structure (verified tree)

```
Eidolon/
├── pyproject.toml
├── README.md                        # narrative docs (partially stale; see §15)
├── code_docs/                       # generated state docs (this file)
├── experiments/                     # experiment DEFINITIONS (data, not framework)
│   ├── run.py                       # CLI loader/runner for definitions
│   └── definitions/
│       ├── food_growth.py
│       ├── independent_replication.py
│       └── sexual_reproduction.py   # hosts 6 named experiments (see §9.5)
├── src/eidolon/
│   ├── config.py                    # all dataclass config + validation (§4)
│   ├── main.py                      # interactive bootstrap + tick pump (§10.4)
│   ├── agents/
│   │   ├── agent.py                 # Agent dataclass + invariants
│   │   ├── agent_factory.py         # explicit construction path
│   │   ├── identity.py              # immutable lineage identity
│   │   ├── inheritance.py           # midpoint combine + stochastic rounding
│   │   ├── mutation.py              # bounded independent mutations
│   │   ├── phenotype.py             # immutable traits
│   │   ├── phenotype_factory.py     # seeded initial traits
│   │   ├── physiology.py            # trait-scaled need deltas
│   │   ├── reproduction.py          # eligibility, pairs, births (§7)
│   │   └── sex.py                   # FEMALE / MALE enum
│   ├── ai/
│   │   ├── perception.py            # vision-square food scan
│   │   ├── decision.py              # utility score + argmax
│   │   └── utility.py               # EMPTY (reserved, no content)
│   ├── core/
│   │   ├── clock.py                 # SimulationClock (tick counter)
│   │   ├── food_system.py           # grow / consume / spread (§6)
│   │   ├── population_lifecycle.py  # births/attempt/mutation counters
│   │   └── simulation.py            # orchestration (§5)
│   ├── experiments/                 # framework (§9)
│   │   ├── analysis.py  checkpoint.py  comparison.py  metrics.py
│   │   ├── reporting.py result.py      runner.py      scenario.py  spec.py
│   ├── generation/
│   │   ├── agent_generator.py       # initial population placement
│   │   ├── biome_classifier.py      # threshold rules
│   │   ├── decoration_{generator,rules,selector,suitability}.py
│   │   ├── flora_{rules,selector,suitability}.py
│   │   ├── food_generator.py        # flora + initial food placement
│   │   ├── initial_food.py          # capacity × fill range
│   │   ├── noise_generator.py       # Perlin via `noise.pnoise2`
│   │   ├── noise_map.py             # bounded float grid
│   │   ├── vegetation_density.py    # tile vegetation probability
---

## 4. Configuration system (`src/eidolon/config.py`)

All configuration is structured as nested dataclasses rooted in `EidolonConfig`.
Validation runs via `config.validate()`, checking boundaries, finiteness, and
inter-field consistency.

- **`RunConfig`**: `seed=1078`, `render_fps=60`,
  `base_simulation_ticks_per_second=5.0`, `simulation_speed_presets=(1, 10, 100)`
- **`WorldConfig`**: `width=56`, `height=56`
- **`TerrainConfig`**: Elevation, temperature, moisture noise settings (`NoiseConfig`),
  plus `elevation_cooling_factor=0.20`, `temperature_variation_amplitude=0.20`
- **`BiomeConfig`**: `sea_level=0.40`, `tundra_temperature=0.20`,
  `desert_temperature=0.60`, `desert_moisture=0.40`, `forest_moisture=0.60`
- **`VegetationConfig`**: Densities, multipliers, and `flora_spread_probability=0.01`
- **`PopulationConfig`**: `initial_agent_spawn_probability=0.4`,
  `initial_population_limit=None`, `starting_energy=100.0`, `starting_hunger=0.0`,
  `starting_age=0`, `recent_memory_size=5`
- **`PhenotypeConfig`**: Bounded traits for vision radius, metabolic rate,
  feeding efficiency, and `female_birth_probability=0.5`
- **`NeedsConfig`**: Rate constants, maximums (`100.0`), food requests (`1.0`), and
  `starvation_death_probability=0.05`
- **`MortalityConfig`**: `random_death_probability=0.00005`,
  `newborn_mortality_probability=0.001`, `newborn_mortality_age=50`,
  `old_age_start=800`, `old_age_death_probability=0.001`
- **`ReproductionConfig`**: Maturity (`50`), energy costs/thresholds, cooldown (`120`),
  conception probability (`0.01`), mate-seeking probability (`0.15`)
- **`AIConfig`**: `food_weight=1.0`, `travel_cost_weight=0.5`

---

## 5. Simulation core (`src/eidolon/core/simulation.py`)

`Simulation` owns tick ordering and multi-stream RNG initialization.

### 5.1 Tick Order (`Simulation.step()`)
1. **Food growth & spread**: `food_system.grow(world, delta_time=1.0)` then
   `food_system.spread(world)`.
2. **Agent updates**: `update_all_agents()` (builds transient occupancy index,
   updates needs, executes decision/movement/eating per alive agent).
3. **Reproduction pass**: `run_reproduction_pass()` (discovers adjacent pairs,
   filters eligibility, resolves conception, creates offspring).
4. **Clock advance**: `clock.advance()` (+1 tick).

### 5.2 Seed & RNG Independence
To maintain determinism across subsystems, `Simulation` derives four separate
`random.Random` streams from the base seed:
- `self.random` = `seed` (general / wandering)
- `self.reproduction_rng` = `seed + 4` (conception rolls)
- `self.mutation_rng` = `seed + 5` (trait recombination + mutations)
- `self.mortality_rng` = `seed + 6` (survival/death probability rolls)
- `self.flora_spread_rng` = `seed + 7` (flora spreading probability rolls)

│   │   └── world_generator.py       # elevation/temperature/moisture → tiles
│   ├── interface/
│   │   ├── controls.py  inspector.py  timeline.py  ui.py   (§11)
│   ├── rendering/
│   │   ├── agent_renderer.py  camera.py  overlays.py
│   │   ├── pygame_renderer.py renderer.py  theme.py  world_renderer.py
│   └── world/
│       ├── biome.py  decoration.py  flora.py  geometry.py
│       ├── layers.py (EMPTY)  position.py  tile.py  world.py
└── tests/                           # 176 tests (§13)
    ├── agents/ config/ debug/ experiments/
    ├── generation/ interface/ rendering/ simulation/
```

<!-- CONTINUE -->
---

## 6. World, Biomes, and Vegetation (`src/eidolon/world/` & `generation/`)

### 6.1 Terrain & Biomes
- **World grid**: `width` × `height` matrix of `Tile` instances.
- **Elevation**: Perlin noise (`scale=70.0`, 4 octaves) normalized to `[0, 1]`.
- **Temperature**: Latitude gradient (`cos(latitude)`) − elevation cooling + local noise.
- **Moisture**: Perlin noise (`scale=120.0`, 3 octaves).
- **Biomes (`Biome` enum)**: `WATER` (< sea level), `TUNDRA` (cold), `DESERT`
  (hot & dry), `FOREST` (very wet), `GRASS` (default land).

### 6.2 Flora & Decorations
- **Flora types (`FloraType`)**: `BUSH`, `CACTUS_1`, `CACTUS_2`, `MUSHROOM`,
  `TREE_1`, `TREE_2`.
- **Placement**: Governed by `VegetationConfig` biome base density, temperature
  suitability ranges, and weighted selection (`FoodGenerator`).
- **Tile state**: `flora`, `food`, `food_capacity`, `food_growth_rate`,
  `decoration`, `elevation`, `temperature`, `moisture`, `biome`.
- **Decorations (`DecorationType`)**: Flowers, pebbles, rocks (and snow-covered variants).
  Mutually exclusive with flora on the same tile.

### 6.3 Runtime Flora Spreading (`FoodSystem.spread`)
Each tick, `FoodSystem.spread(world)`:
1. Gathers all existing flora-bearing tiles as sources.
2. For each source, checks 8-connected neighbors.
3. Skips occupied targets (existing flora, decoration, or water).
4. Evaluates biome/temperature/moisture suitability using `get_flora_suitability`.
5. Rolls against `flora_spread_probability` (default `0.01`).
6. On success, establishes the source flora type on the target tile with a small
   initial food fill.

---

## 7. Agent Biology and Reproduction (`src/eidolon/agents/`)

### 7.1 Agent State & Needs
- **Needs**: Hunger increases (`+0.25/tick`), energy decreases (`-0.5/tick` × metabolic
  rate). Age increments by 1 per tick.
- **Memory**: `deque[Position]` (`maxlen=5`) tracks recent positions to avoid immediate loops.
- **Perception**: `find_visible_food` scans Chebyshev square bounded by `vision_radius`.
- **Decision**: `choose_food_target` scores visible food using food amount, distance,
  and hunger factor.
- **Eating**: Consumes up to `fixed_food_request` (`1.0`), reducing hunger and restoring energy.

### 7.2 Mortality
Stochastic survival checks per tick combine:
- Background random death probability (`0.00005`)
- Newborn mortality probability (`0.001` if age ≤ 50)
- Old age mortality probability (`0.001` if age ≥ 800)
- Starvation death probability (`0.05` if energy ≤ 0.0)

### 7.3 Sexual Reproduction
- **Eligibility**: Alive, age ≥ maturity (`50`), reproductive drive ≥ `0.8`,
  hunger ≤ `25.0`, energy ≥ parent cost + min remaining (`20.0 + 45.0 = 65.0`),
  cooldown elapsed (`120` ticks since last birth).
- **Discovery**: `discover_adjacent_pairs` finds distinct, alive, opposite-sex
  neighbors within Chebyshev distance 1.
- **Conception & Birth**: Probabilistic (`conception_probability` × min drive).
  Parents pay energy cost, reset drive to 0.0, and set cooldown tick.
- **Inheritance & Mutation**: Midpoint trait combination with stochastic rounding
  (`inheritance.py`), followed by bounded independent mutations (`mutation.py`).
- **Identity**: `AgentIdentity` tracks unique ID, birth tick, parent IDs tuple,
  and generation number (founder = 0).

---

## 8. Rendering and Interface (`src/eidolon/rendering/` & `interface/`)

- **Renderer (`PygameRenderer`)**: Manages window setup, event dispatch, and the
  main render loop (~5 FPS target in main script, configurable speed presets).
- **View Modes**: `NORMAL`, `ELEVATION`, `TEMPERATURE`, `MOISTURE`, `FOOD`, `ASCII`.
- **WorldRenderer**: Draws biome terrain cells, food capacity arcs, and flora symbols.
- **AgentRenderer**: Draws agent glyphs, sex colors (female accent, male info),
  status rings (low energy, hungry, mate-ready, juvenile), and vision radius circles.
- **Inspector**: Side panel displaying world summary demographics (when unselected) or
  detailed agent genealogy, phenotype, drive, energy/hunger bars, and recent path.
- **Timeline**: Bottom rail supporting history scrubbing across captured checkpoints
  (up to 400 ticks of history).

---

## 9. Experiment Framework (`src/eidolon/experiments/`)

Provides a rigorous, reproducible framework for simulation research:
- **`Scenario`**: Encapsulates baseline configuration and initial checkpoint creation.
- **`ConfigOverride` & `resolve_run_config`**: Restricts overrides to allowed initialization
  and runtime configuration paths.
- **`Checkpoint`**: Captures complete world state, agent states, step tick, and all 5
  RNG states (`rng`, `reproduction_rng`, `mutation_rng`, `mortality_rng`, `flora_spread_rng`),
  permitting exact restoration.
- **`MetricRegistry` & `MetricSampler`**: Samples custom or built-in metrics (population,
  food, biomes, trait averages/variances) at configurable intervals.
- **`ExperimentRunner`**: Executes run specifications under `SHARED_CHECKPOINT` or
  `INDEPENDENT_INITIALIZATION` modes, handling exceptions gracefully (`RunResult.failed`).
- **`compare_results` & `analyze_results`**: Computes absolute/relative differences against
  baselines and statistical aggregates (mean, median, std dev, variance).

### 9.1 Named Experiment Definitions
Defined in `experiments/definitions/`:
1. `food_growth`: food growth rate sweep across 0.5×, 1.0×, 1.5×, 2.0×
2. `independent_replication`: 5-seed independent run comparison
3. `no-reproduction-control`: sexual reproduction disabled baseline
4. `baseline-lifecycle`: normal sexual reproduction & lifecycle
5. `resource-pressure`: initial vegetation density sweep (0.5× to 1.5×)
6. `mutation-sweep`: trait mutation probability sweep (0.00 to 0.15)
7. `initial-variation`: trait initial spread sweep
8. `starvation-mortality`: starvation probability sweep (0.01 to 0.10)

Run via CLI: `python experiments/run.py <experiment_name>`

---

## 10. Entry Point (`src/eidolon/main.py`)

Interactive observatory bootstrap:
1. Validates global `CONFIG` (seed `1078`, `56x56` world).
2. Generates world (`WorldGenerator`), populates flora/food (`FoodGenerator`),
   decorations (`DecorationGenerator`), and initial agents (`AgentGenerator`).
3. Instantiates `Simulation` with seed `1078`.
4. Creates interactive timeline buffer (`deque` maxlen=6 checkpoints every 100 ticks).
5. Instantiates `PygameRenderer` desktop visualization shell.
6. Runs main Pygame event pump + step loop until quit.

---

## 11. Test Suite Overview (`tests/`)

Total tests: **176** (100% passing). Breakdown by package:

| Directory | Module count | Test count | Domain |
|---|---|---|---|
| `tests/agents/` | 7 | 49 | Identity, phenotype, physiology, inheritance, mutation, reproduction |
| `tests/config/` | 1 | 19 | Configuration model validation & defaults |
| `tests/debug/` | 1 | 4 | Biome classification diagnostics |
| `tests/experiments/` | 3 | 13 | Scenario, checkpoint capture/restore, metric sampler |
| `tests/generation/` | 13 | 44 | Noise, terrain, biomes, flora/decorations, food density |
| `tests/interface/` | 3 | 14 | Inspector, timeline seek, zoom controls |
| `tests/rendering/` | 3 | 8 | Agent renderer, ASCII map, reproduction display |
| `tests/simulation/` | 10 | 24 | Food growth/spread, determinism, pressure, mortality |

---

## 12. Recommended Next Steps for the Simulation

Based on the actual codebase gap analysis (and disregarding outdated roadmap notes):

1. **Flora Lifecycle / Death**: Plants currently persist indefinitely once established.
   Adding an age or suitability-driven death condition would complete the plant lifecycle.
2. **Seasonal Environmental Simulation**: Temperature and moisture are currently static
   noise layers. A seasonal shift tick modifier would create dynamic food availability.
3. **Terrain-Based Movement Cost**: Agents currently move onto any non-occupied, inside-world
   tile at uniform speed. Adding terrain/biome movement cost would make spatial behavior richer.
4. **Agent Memory & Spatial Cognition**: Agents currently wander randomly when no food
   is visible. Persistent spatial memory (remembering past food locations or biome boundaries)
   would improve agent autonomy.
