# Eidolon

Eidolon is a long-term world simulation project built around a simple idea:

> Build a world simulator, not a game.

The goal is to create a persistent world in which environmental systems, resources, organisms, agents, and eventually societies interact through a set of underlying rules.

The player is not intended to be the center of the world. Instead, the world should continue to evolve according to its own systems.

The project is intentionally being developed incrementally. The current implementation is only the foundation of the larger simulation.

---

## Current State

Eidolon currently contains the first generation of its environmental and resource systems.

Implemented systems currently include:

- Deterministic procedural world generation using Perlin noise
- Elevation generation
- Latitude-based temperature generation with elevation effects
- Moisture generation
- Rule-based biome classification
- Environment-aware flora generation
- Flora suitability scoring
- Weighted flora selection
- Initial food generation
- Runtime food regeneration and consumption
- **Flora spreading to adjacent suitable tiles (biome-aware, probability-based)**
- Environment-aware decoration generation
- Basic autonomous agent movement and wandering
- Basic perception and food-target selection
- Basic hunger, energy, and aging
- Sexual reproduction with inherited and mutated traits
- Reproductive drive, probabilistic conception, mate-seeking movement, and
  food regrowth tuned for population persistence
- Probabilistic infant, random, old-age, and starvation mortality
- Deterministic headless simulation testing
- Multi-seed generation testing
- Resource-pressure testing

The current world contains:

- Grass
- Forest
- Desert
- Tundra
- Water

Food-producing flora currently includes:

- Trees
- Bushes
- Cacti
- Mushrooms

Environmental decorations currently include:

- Flowers
- Pebbles
- Rocks
- Snow-covered variants

The project is still far from its long-term goal. Most higher-level simulation systems have not been implemented yet.

---

## Design Philosophy

Eidolon is being developed around a systems-first approach.

The goal is for complex behavior to emerge from simpler underlying systems rather than being directly scripted.

A simplified long-term model is:

    World
      ↓
    Terrain
      ↓
    Climate
      ↓
    Resources
      ↓
    Flora
      ↓
    Fauna
      ↓
    Agents
      ↓
    Societies
      ↓
    Civilizations

The project should increasingly move toward relationships such as:

    Elevation
        ↓
    Temperature / rainfall
        ↓
    Vegetation
        ↓
    Food availability
        ↓
    Animal populations
        ↓
    Agent behavior
        ↓
    Settlements

rather than independently generating every layer.

A new system should ideally answer:

> Does this make the world more believable?

rather than simply:

> Does this add another game mechanic?

---

## Architecture

The project is being structured so that major systems have clear responsibilities and can be developed or tested independently.

The current high-level flow is:

                         World Seed
                             │
                             ▼
                     World Generation
                             │
            ┌────────────────┼────────────────┐
            ▼                ▼                ▼
        Elevation        Temperature        Moisture
            │                │                │
            └────────────────┼────────────────┘
                             ▼
                          Biomes
                             │
                  ┌──────────┴──────────┐
                  ▼                     ▼
                Flora              Decorations
                  │
                  ▼
                 Food
                  │
                  ▼
                Agents
                  │
                  ▼
              Simulation
                  │
                  ▼
              Rendering

The important distinction is between generation and runtime simulation.

### Generation

Generation establishes the initial state of a world.

Examples:

- World terrain
- Environmental maps
- Biomes
- Flora
- Initial food
- Decorations
- Initial agents

### Simulation

The simulation changes that state over time.

Examples currently include:

- Agent movement
- Hunger and energy changes
- Food consumption
- Food regeneration
- Agent death

This separation is intended to remain important as Eidolon grows.

---

## World Generation

World generation is deterministic and seed-based.

Environmental maps are generated using Perlin noise and normalized into a 0.0 - 1.0 range.

### Elevation

Elevation is currently generated using Perlin noise at a relatively large spatial scale to create broad geographic features.

Elevation is then used when determining other environmental properties and whether a location becomes water or land.

### Temperature

Temperature is no longer an independent random map.

The current model uses:

    Latitude
        +
    Elevation
        +
    Local noise variation
        ↓
    Temperature

Latitude provides the large-scale temperature gradient, with warmer conditions around the equator and colder conditions toward the poles.

Elevation reduces temperature, allowing higher regions to become colder than nearby lowlands.

### Moisture

Moisture is currently generated using Perlin noise.

The long-term goal is to replace increasingly independent environmental noise with more causally connected systems such as rainfall, wind, terrain, and water.

### Biomes

Biomes are derived from environmental conditions rather than manually placed.

The current biomes are:

    GRASS
    FOREST
    WATER
    DESERT
    TUNDRA

Biome classification currently considers elevation, temperature, and moisture.

---

## Flora and Food

Food is no longer treated as a random value scattered across the map.

Instead, food is produced by flora.

The current conceptual model is:

    Environment
        ↓
    Vegetation density
        ↓
    Flora suitability
        ↓
    Flora selection
        ↓
    Food capacity
        ↓
    Initial food
        ↓
    Runtime growth / consumption

### Flora

Current food-producing flora types are:

    TREE_1
    TREE_2
    BUSH
    CACTUS_1
    CACTUS_2
    MUSHROOM

A tile stores:

    flora
    food
    food_capacity
    food_growth_rate

This means a plant can exist even when its currently available food is zero.

For example:

    Tree
     ├── exists
     ├── capacity = 10
     ├── current food = 0
     └── growth rate = 0.05

The tree can then regenerate food over time.

### Flora suitability

Flora rules contain environmental constraints such as:

- temperature range
- moisture range
- density
- selection weight
- food capacity
- growth rate
- initial food range

Suitability is calculated continuously rather than as a simple yes/no decision.

A flora can therefore be:

- unsuitable
- poorly suited
- moderately suited
- highly suited

depending on the environmental conditions of the tile.

### Food

Food has three important runtime properties:

    Current amount
    Capacity
    Growth rate

Food can be consumed down to zero, but cannot become negative.

Food regeneration cannot exceed the flora's capacity.

This provides the basis for future resource scarcity and overconsumption.

---

## Decorations

Decorations are currently separate from food-producing flora.

They represent environmental objects that do not directly participate in the food system.

Current decoration types include:

- Flowers
- Pebbles
- Rocks
- Snow-covered pebbles
- Snow-covered rocks

Decoration generation is environment-aware and uses biome, temperature, and moisture conditions to determine which decorations can occur.

At the current stage, a tile supports either:

    flora

or:

    decoration

but not both.

This is mainly a rendering constraint for the current asset set and is not intended to be a permanent limitation of the simulation.

---

## Agent Simulation

Agents currently have basic autonomous behavior.

The current simulation loop roughly follows:

    Update needs
        ↓
    Perception
        ↓
    Decision
        ↓
    Movement
        ↓
    Interaction

Current agent-related behavior includes:

- Hunger
- Energy
- Age
- Alive/dead state
- Movement
- Wandering
- Basic food perception
- Basic food targeting
- Food consumption

Agents are currently generated using a seeded random process.

The current agent model is intentionally simple and will be expanded substantially in future milestones.

---

## Runtime Food System

The runtime FoodSystem is responsible for changing food and flora after world generation.

It currently supports:

### Growth

Food regenerates over simulation time:

    food
      ↓
    growth
      ↓
    food

Food cannot exceed its capacity.

### Consumption

Agents request food through the food system.

The food system returns the amount that was actually available and consumed.

For example:

    Requested: 3.0
    Available: 1.5

    Consumed: 1.5
    Remaining: 0

This prevents resources from becoming negative and provides the foundation for future competition between agents.

### Flora Spreading

Flora can spread to adjacent tiles each tick:

    Source flora
         ↓
    Check 8 neighbors for suitable empty tiles
         ↓
    Biome/temperature/moisture suitability check
         ↓
    Probability roll (configurable per-tick chance)
         ↓
    New flora established with inherited properties

- Spreading respects biome suitability rules (temperature, moisture ranges)
- Tiles with existing flora or decorations cannot be colonized
- Water biome tiles are excluded
- New flora starts with a random initial food fill within the species' configured range
- Spread probability is configurable via `vegetation.flora_spread_probability` (default 0.01/tick)
- Uses a dedicated independent RNG stream for deterministic reproducibility

---

## Determinism

Determinism is an important part of the project's design.

A seed should produce a reproducible world and simulation.

The project currently uses independent random streams for different systems so that changes in one generation subsystem do not unnecessarily alter randomness in another.

Deterministic tests currently verify that:

    Same seed
        ↓
    same generated state

while different seeds produce different worlds and simulation states.

This will become increasingly important when investigating emergent behavior.

---

## Testing

Tests are organized by the system they validate.

    tests/
    ├── agents/
    │   ├── test_agent.py
    │   ├── test_identity.py
    │   ├── test_inheritance.py
    │   ├── test_mutation.py
    │   ├── test_phenotype.py
    │   ├── test_physiology.py
    │   └── test_reproduction.py
    │
    ├── config/
    │   └── test_config.py
    │
    ├── debug/
    │   └── test_biomes.py
    │
    ├── experiments/
    │   ├── test_framework.py
    │   ├── test_reproduction_checkpoint.py
    │   └── test_reproduction_metrics.py
    │
    ├── generation/
    │   ├── test_biome_classifier.py
    │   ├── test_decoration_generation.py
    │   ├── test_decoration_selection.py
    │   ├── test_decoration_suitability.py
    │   ├── test_default_population.py
    │   ├── test_flora_selection.py
    │   ├── test_flora_suitability.py
    │   ├── test_food_generation.py
    │   ├── test_initial_food.py
    │   ├── test_noise.py
    │   ├── test_vegetation_density.py
    │   └── test_world_generation.py
    │
    ├── interface/
    │   ├── test_inspector.py
    │   ├── test_timeline.py
    │   └── test_zoom_controls.py
    │
    ├── rendering/
    │   ├── test_agent_renderer.py
    │   ├── test_ascii_map.py
    │   └── test_reproduction_display.py
    │
    └── simulation/
        ├── test_default_reproduction.py
        ├── test_food_system.py
        ├── test_mate_seeking.py
        ├── test_natural_mortality.py
        ├── test_occupancy_index.py
        ├── test_reproduction_integration.py
        ├── test_resource_pressure.py
        ├── test_simulation_determinism.py
        ├── test_simulation_headless.py
        └── test_starvation_mortality.py

The current tests cover areas such as:

- Environmental map ranges
- Multi-seed generation
- Biome distributions
- Flora suitability
- Weighted flora selection
- Food initialization
- Decoration suitability
- Decoration generation
- Food growth
- Food consumption
- Flora spreading and biome constraints
- Agent needs, phenotype, inheritance, mutation
- Sexual reproduction and mate-seeking behavior
- Mortality (infant, random, old-age, starvation)
- Simulation invariants
- Deterministic simulation state
- Resource pressure at different population levels
- Headless simulation performance
- Experiment checkpoints and metrics
- Interface components (inspector, timeline, zoom)
- Rendering layers and ASCII map

Headless tests are particularly useful because they allow long simulations to be run without the rendering loop.

---

## Running Eidolon

The project uses a pyproject.toml configuration and requires Python 3.11 or newer.

Install the project in editable mode:

    pip install -e .

Run the current application:

    python src/eidolon/main.py

The default launch uses a 56x56 world, a 0.02 agent spawn probability, and no
initial population limit. There is no hard population ceiling. Mortality
includes a 0.05 starvation-death chance at zero energy, a low background risk,
an infant risk through age 50, and an old-age risk beginning at age 800.
Reproductive drive builds for mature, healthy agents; conception remains
probabilistic and requires an adjacent eligible partner. Values are configured
in `src/eidolon/config.py`.

### Reading the simulator

The top bar carries run-level values: seed, tick, living population, and total
births. The active speed remains visible in the controls. With no agent
selected, the field record shows demographic averages, mean environmental
conditions, biome coverage, and food availability and growth. Selecting an
agent reveals its ancestry, phenotype, needs, reproductive state, recent path,
and the environment and food at its current tile. Scroll the field record with
the mouse wheel when its contents extend beyond the panel.

The `ASCII` control or `A` key switches the map to a glyph atlas: `~` water,
`.` grass, `T` forest, `:` desert, `^` tundra, `*` flora, `@` agents, `&`
multiple agents in one sample, `+` food, `!` low-energy agents, `h` hungry
agents, `R` mate-ready agents, `j` juveniles, and `X` the selected agent. The
`ASCII` button or `A` key toggles back to the previous map layer, and the
button label changes to `Map` while ASCII is active. The map samples nearby
tiles when zoomed out so the glyphs remain legible. `0` restores the biome map;
`E`, `T`, `M`, and `R` show
elevation, temperature, moisture, and food. `L` cycles through map layers.

The `Show` checkboxes on the map independently toggle terrain, resources,
agents, low-energy agents, hungry agents, reproduction-ready agents, and
juveniles. The status checkboxes highlight those agent groups, or show only
those groups when the general agent layer is off. The manual `Birth pass`
pauses the run and reports adjacent pairs checked, births, and mutations in
the top bar.

Drag the timeline to seek through recent history. The mouse wheel zooms the
world map; `Space` pauses or resumes, `1`/`2`/`3` select speed, and `F` follows
the selected agent.

Run a generation test:

    python tests/generation/test_world_generation.py

Run the headless simulation:

    python tests/simulation/test_simulation_headless.py

Run the CLI directly:

    python -m eidolon.run --seed 42 --ticks 1000 --out results/run1

Run the test suite:

    python -m pytest tests -q

Current test count: 191 passing tests.

Run the determinism test:

    python tests/simulation/test_simulation_determinism.py

Run the resource-pressure experiment:

    python tests/simulation/test_resource_pressure.py

---

## Project Structure

The current source structure is approximately:

    src/eidolon/
    │
    ├── agents/
    │   └── ...
    │
    ├── ai/
    │   └── ...
    │
    ├── core/
    │   ├── clock.py
    │   ├── food_system.py
    │   └── simulation.py
    │
    ├── generation/
    │   ├── agent_generator.py
    │   ├── decoration_generator.py
    │   ├── decoration_rules.py
    │   ├── decoration_selector.py
    │   ├── decoration_suitability.py
    │   ├── food_generator.py
    │   ├── flora_rules.py
    │   ├── flora_selector.py
    │   ├── flora_suitability.py
    │   ├── initial_food.py
    │   ├── noise_generator.py
    │   ├── noise_map.py
    │   ├── vegetation_density.py
    │   └── world_generator.py
    │
    ├── rendering/
    │   ├── pygame_renderer.py
    │   └── renderer.py
    │
    ├── world/
    │   ├── biome.py
    │   ├── decoration.py
    │   ├── flora.py
    │   ├── geometry.py
    │   ├── layers.py
    │   ├── position.py
    │   ├── tile.py
    │   └── world.py
    │
    └── main.py

The exact structure will continue to evolve as the simulation becomes more sophisticated.

---

## Current Limitations

Eidolon is still in an early stage.

Important limitations of the current implementation include:

- Temperature and moisture are still simplified environmental models.
- Moisture is currently noise-driven rather than derived from a full rainfall/water-cycle model.
- There is no seasonal simulation yet.
- There is no wind or atmospheric model.
- Rivers, lakes, erosion, and water flow are not simulated.
- **Flora does not yet have a full lifecycle or death mechanism (plants persist indefinitely once established).**
- Flowers are currently only decorations.
- Decorations currently occupy their own tile rather than using multiple render layers.
- Agents have a very simple needs model.
- Agent food consumption is currently primitive.
- There are no animal populations or ecological food chains yet.
- Agents do not actively seek mates; reproduction occurs when eligible agents
  meet.
- There is no disease system yet.
- There are no social systems.
- There is no economy, trade, culture, government, warfare, or civilization system.
- Persistent save/load is not implemented. The interactive timeline can replay
  the most recent 400 ticks.

These limitations are intentional. The project is being built from lower-level systems upward rather than implementing civilizations first.

---

## Long-Term Direction

The long-term architecture is intended to grow toward:

    Engine
    │
    ├── World Generation
    ├── Environment Simulation
    ├── Resource Simulation
    ├── Flora
    ├── Fauna
    ├── Agent Cognition
    ├── Social Systems
    ├── Economy
    ├── Culture
    ├── Rendering
    ├── Debug Tools
    └── Save / Load

The intended progression is approximately:

    Physics
        ↓
    Environment
        ↓
    Biology
        ↓
    Needs
        ↓
    Memory
        ↓
    Decision-making
        ↓
    Planning
        ↓
    Communication
        ↓
    Social behavior
        ↓
    Culture
        ↓
    Civilization

The aim is not to hardcode civilizations into the world.

The aim is to build enough interacting systems that civilizations could eventually emerge from the simulation.

---

## Development Philosophy

Eidolon is being developed as a long-term systems project.

The priority is not to implement every feature as quickly as possible. Instead, each major subsystem should be:

- understandable
- testable
- deterministic where appropriate
- replaceable
- reasonably independent
- connected to other systems through clear interfaces

The project will deliberately evolve from simple approximations toward more sophisticated simulations.

For example:

    Current:

    Moisture ← Perlin noise

    Future:

    Elevation
        ↓
    Wind
        ↓
    Rainfall
        ↓
    Water
        ↓
    Soil moisture
        ↓
    Vegetation

The same principle applies to increasingly complex biological and social systems.

---

## Status

Eidolon is an active work in progress.

The current implementation represents Phase A (Foundation Hardening) of the build.

Baseline: Python 3.11.9, 191 passing tests.

Key completed systems:
- Deterministic procedural world generation (Perlin noise)
- Environment-aware flora and food placement with spreading
- Autonomous agents with needs (hunger, energy, age)
- Sexual reproduction with lineage tracking
- Event logging with ring buffer and optional disk sink
- Snapshot persistence with gzip-compressed JSON
- Headless simulation CLI (`python -m eidolon.run`)

The long-term goal is a world that can run for extended periods and produce complex behavior from the interaction of relatively simple underlying rules.

## Copyright

© 2026 Dhairya Sood. All rights reserved.

This repository is publicly available for viewing and reference.
No permission is granted to reproduce, modify, distribute, or reuse
the source code or substantial portions of it without prior written
permission from the copyright holder.