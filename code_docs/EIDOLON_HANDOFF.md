# Eidolon — Project Handoff Document

> **Purpose:** This document is the handoff point for continuing Eidolon in a fresh chat.
>
> It records the project's current architecture, completed work, design decisions, current state, and the exact next direction.
>
> **Important:** Do not restart completed work, redesign the architecture unnecessarily, or introduce version-by-version implementation stages unless explicitly requested.

---

# 1. Project Identity

**Project:** Eidolon

**Description:**

> A living world of autonomous agents where civilizations emerge from simple rules.

**Primary philosophy:**

Eidolon is being built as a **systems-first multi-agent simulation**, not as a conventional game.

The intended long-term causal stack is:

```text
physics
    ↓
biology
    ↓
psychology
    ↓
memory
    ↓
decision-making
    ↓
planning
    ↓
communication
    ↓
social behavior
    ↓
culture
    ↓
civilization
```

The central design principle is:

> **Emergence should come from underlying rules rather than hardcoded high-level behavior.**

Examples that influenced the philosophy include Minecraft, Dwarf Fortress, and Conway's Game of Life.

The project should prioritize:

- explainability,
- deterministic/reproducible simulation,
- inspectability,
- experimental tooling,
- replayability,
- visualization,
- and a clean architecture that can scale in complexity.

---

# 2. User's Development Preference

The user does **not** want to spend excessive time learning renderer/UI implementation details.

For renderer/UI work:

- provide finished files,
- avoid making the user learn the rendering implementation,
- preserve the simulation architecture,
- make the interface polished and usable.

For architectural/simulation work:

- think and design thoroughly before coding,
- do not rush into implementation,
- avoid artificial "V1 → V2 → V3" progression when the architecture can reasonably be designed properly in one pass,
- provide complete updated files in chat when code is requested,
- do not assume files are being silently modified on the user's machine,
- clearly state exactly which files are being changed.

The user explicitly prefers receiving code **directly in the chat**, usually as complete files that can be copied with the UI copy button.

---

# 3. Current Repository

Repository:

```text
D:\College Work\github projects\Eidolon
```

Current broad structure:

```text
Eidolon/
├── assets/
├── code_docs/
├── src/
│   └── eidolon/
├── tests/
├── .gitignore
├── pyproject.toml
└── README.md
```

Important source areas:

```text
src/eidolon/
├── agents/
├── ai/
├── core/
├── generation/
├── rendering/
├── interface/
├── world/
├── config.py
└── main.py
```

---

# 4. Current Rendering / Interface Layer

The renderer/UI was substantially redesigned earlier.

Current rendering-related files:

```text
src/eidolon/rendering/
├── __init__.py
├── pygame_renderer.py
├── renderer.py
├── agent_renderer.py
├── camera.py
├── overlays.py
├── theme.py
└── world_renderer.py
```

Current interface files:

```text
src/eidolon/interface/
├── __init__.py
├── controls.py
├── inspector.py
├── timeline.py
└── ui.py
```

The UI is called:

```text
Eidolon — World Observatory
```

The design direction is a dark observatory-style simulation interface.

It includes:

- world viewport,
- observer panel,
- agent inspection,
- population information,
- food information,
- tick information,
- timeline,
- play/pause,
- speed controls,
- step,
- fit,
- center,
- zoom/view information.

The renderer has already been made substantially more polished than the original prototype.

The user specifically noticed and iterated on:

- text readability,
- blurry/hazy UI text,
- initial window sizing/appearance,
- fit/center behavior,
- simulation speed.

Do not casually replace this UI architecture while working on simulation features.

---

# 5. Git State / Completed Rendering Commits

The user committed the rendering layer as:

```text
a351d5b — refactor pygame visualization layer
```

This commit included:

```text
src/eidolon/rendering/renderer.py
src/eidolon/rendering/pygame_renderer.py
src/eidolon/rendering/camera.py
src/eidolon/rendering/world_renderer.py
src/eidolon/rendering/agent_renderer.py
src/eidolon/rendering/overlays.py
src/eidolon/rendering/theme.py
```

The interface layer was committed as:

```text
280d516 — add simulation observability interface
```

This commit included:

```text
src/eidolon/interface/__init__.py
src/eidolon/interface/controls.py
src/eidolon/interface/inspector.py
src/eidolon/interface/timeline.py
src/eidolon/interface/ui.py
```

There was also a later modification to:

```text
src/eidolon/main.py
```

which was not part of those two commits at the time of the status output.

Do not assume the exact current Git status without asking the user to run:

```powershell
git status
```

if Git state becomes relevant.

---

# 6. Current Configuration Architecture

The configuration system was a major completed layer before the experiment framework.

The user's original `config.py` was essentially empty.

The goal was to make Eidolon easily runnable and tweakable through a single understandable configuration structure.

The architecture now uses:

```python
CONFIG
```

as the normal application's configuration instance.

The configuration is structured rather than a flat collection of constants.

The conceptual structure is:

```text
EidolonConfig
├── run
├── world
├── terrain
├── biome
├── vegetation
├── population
├── needs
└── ai
```

The exact current field names should be taken from the user's current `src/eidolon/config.py` before modifying it.

Important principle:

> `config.py` is the canonical configuration model for Eidolon.

Do not create a second parallel configuration hierarchy for experiments.

---

# 7. Configuration Design Decisions

The configuration system should remain:

- easy to read,
- easy to tweak,
- grouped by conceptual system,
- validated,
- and usable both by the normal application and future experiments.

Important distinction:

```text
Normal application:

CONFIG
    ↓
EidolonConfig instance
```

Experiments should eventually use:

```text
isolated EidolonConfig instances
```

rather than mutating the global `CONFIG`.

This distinction is central to the experiment framework.

---

# 8. Configuration Categories

The configuration design covers these conceptual categories:

## RUN

Includes things such as:

```text
SEED
RENDER_FPS
BASE_SIMULATION_TICKS_PER_SECOND
```

The seed is the master deterministic seed.

---

## WORLD

Includes:

```text
WORLD_WIDTH
WORLD_HEIGHT
```

---

## TERRAIN

Includes grouped noise/model parameters for:

```text
elevation
temperature
moisture
```

and temperature model influences such as:

```text
elevation cooling
local variation
latitude influence
```

---

## BIOME

Includes thresholds such as:

```text
sea level
tundra temperature
desert temperature
desert moisture
forest moisture
```

---

## VEGETATION

Global vegetation tuning belongs here.

Detailed per-flora rules remain in:

```text
generation/flora_rules.py
```

rather than being duplicated in config.

Current global concepts include:

```text
global food growth multiplier
global initial food multiplier
```

with room for future global ecological tuning.

---

## POPULATION

Current prototype population settings include values such as:

```text
starting energy
starting hunger
starting age
starting vision radius
recent memory size
agent spawn probability
```

The exact current names should be read from `config.py`.

---

## NEEDS

Current prototype physiological tuning includes:

```text
maximum hunger
maximum energy
hunger increase per tick
energy drain per tick
fixed food request
hunger reduction per food
energy per food
```

These are intentionally temporary/simple until the proper phenotype/biology system is designed.

---

## AI

Current prototype food-selection parameters include:

```text
food weight
travel cost weight
```

The AI system currently reads these through configuration.

---

# 9. Configuration Validation

`CONFIG.validate()` is called from `main.py`.

Normal startup therefore validates configuration before simulation execution.

Tests were created for configuration.

The user successfully ran:

```powershell
python -m pytest
```

and reached:

```text
28 passed
```

at the relevant configuration/generation checkpoint.

The exact total may change as future tests are added.

---

# 10. pyproject.toml

The project uses setuptools.

Current project dependencies include:

```text
noise==1.2.2
pygame
```

Development dependencies include:

```text
pytest>=8.0
```

The project requires:

```text
Python >= 3.11
```

The package uses the `src` layout:

```toml
[tool.setuptools]
package-dir = {"" = "src"}

[tool.setuptools.packages.find]
where = ["src"]
```

The user confirmed pytest is working.

---

# 11. Testing

The project uses pytest.

Tests are organized conceptually into:

```text
tests/
├── debug/
├── generation/
├── simulation/
└── test_config.py
```

The user previously had a malformed test in:

```text
tests/generation/test_vegetation_density.py
```

where pytest interpreted function parameters as fixtures.

That was corrected using parametrization.

The test suite then reached:

```text
28 passed
```

The test organization rule:

```text
tests/generation/
```

is for generation-related behavior.

```text
tests/simulation/
```

is for runtime simulation behavior.

```text
tests/debug/
```

is for manual/debug-style scripts rather than ordinary pytest unit tests.

---

# 12. Current World Model

Core world files include:

```text
src/eidolon/world/
├── biome.py
├── decoration.py
├── flora.py
├── geometry.py
├── layers.py
├── position.py
├── tile.py
└── world.py
```

`World` currently represents a grid of tiles.

Conceptually:

```text
World
├── width
├── height
└── tiles[y][x]
```

Each `Tile` currently contains fields including:

```text
biome
elevation
temperature
moisture
flora
decoration
food
food_capacity
food_growth_rate
```

`Position` is an immutable coordinate object:

```text
x
y
```

---

# 13. Current Agent Model

Current agent file:

```text
src/eidolon/agents/agent.py
```

The current agent is intentionally simple.

It contains:

```text
id
position
energy
hunger
age
vision_radius
recent_positions
alive
```

The recent movement memory is a `deque`.

The current design explicitly recognizes:

> Biological traits will eventually become a separate, explicit layer.

This is important.

Do not simply add dozens of arbitrary hardcoded attributes to `Agent`.

The next major biological work should introduce a proper phenotype/trait architecture.

---

# 14. Agent Design Direction

The user wants agents to have genuine variation.

Future agents should not all be identical.

The intended direction is:

```text
Agent
    ↓
Phenotype / Traits
    ↓
Physiology
    ↓
Behavior
```

Traits should be designed before implementation.

The eventual system should support:

- individual variation,
- inherited traits,
- reproduction,
- slight mutation,
- trait distributions,
- and later selection.

The user specifically wants reproduction to eventually complete a meaningful life-cycle loop:

```text
birth
→ development
→ needs
→ behavior
→ survival
→ reproduction
→ offspring
→ inheritance
→ mutation
→ next generation
```

However, this work should follow the experiment framework unless the architecture is explicitly changed.

---

# 15. Current Simulation

Current file:

```text
src/eidolon/core/simulation.py
```

Current simulation lifecycle is approximately:

```text
Simulation.step()
    ↓
FoodSystem.grow()
    ↓
update_all_agents()
    ↓
for each agent:
    update needs
    perceive food
    choose food
    move
    eat
    ↓
clock.advance()
```

The current physiology is intentionally simple.

Current need behavior is configuration-driven:

```text
hunger increases
energy decreases
age increases
energy <= 0 → death
```

Eating:

```text
food consumed
↓
hunger decreases
energy increases
```

Movement:

```text
target food → move toward it
no target → wander
```

The simulation uses an RNG.

The runtime seed currently resolves through configuration when no explicit seed is supplied.

---

# 16. Current Food System

Current file:

```text
src/eidolon/core/food_system.py
```

Responsibilities:

- regenerate food on flora tiles,
- consume food,
- ensure food never becomes negative.

It now uses:

```text
CONFIG.vegetation.global_food_growth_multiplier
```

for runtime food growth.

This is an example of the configuration architecture working correctly.

---

# 17. Current AI

Current files:

```text
src/eidolon/ai/decision.py
src/eidolon/ai/perception.py
src/eidolon/ai/utility.py
```

The current food decision system:

1. finds visible food,
2. scores food,
3. selects the best target.

The scoring model currently incorporates:

```text
food amount
hunger factor
travel cost
```

through configuration.

This is prototype AI and should eventually become much richer once the agent phenotype/psychology architecture exists.

---

# 18. Current Generation System

Generation files include:

```text
src/eidolon/generation/
├── agent_generator.py
├── biome_classifier.py
├── decoration_generator.py
├── decoration_rules.py
├── decoration_selector.py
├── decoration_suitability.py
├── flora_rules.py
├── flora_selector.py
├── flora_suitability.py
├── food_generator.py
├── initial_food.py
├── noise_generator.py
├── noise_map.py
├── vegetation_density.py
└── world_generator.py
```

The generation architecture is already reasonably separated.

World generation currently creates:

```text
elevation
temperature
moisture
biome
```

Food generation creates flora and food.

Decoration generation adds environmental decoration.

Agent generation creates initial agents.

---

# 19. Current Vegetation System

`vegetation_density.py` calculates vegetation density using:

```text
base biome density
× moisture factor
× temperature factor
```

The detailed flora definitions remain in:

```text
flora_rules.py
```

rather than being duplicated into configuration.

This separation should be preserved.

---

# 20. Current Main Entry Point

Current file:

```text
src/eidolon/main.py
```

Normal launch:

```powershell
python -m eidolon.main
```

Current startup roughly does:

```text
CONFIG.validate()
    ↓
WorldGenerator(seed=CONFIG.run.seed)
    ↓
generate world
    ↓
independent RNG streams
    ↓
FoodGenerator
    ↓
DecorationGenerator
    ↓
AgentGenerator
    ↓
Simulation
    ↓
PygameRenderer
    ↓
main loop
```

The normal application uses the global `CONFIG`.

The experiment framework must not break this path.

---

# 21. Independent RNG Streams

Generation currently uses independent deterministic random streams conceptually like:

```text
seed
seed + 1 → food RNG
seed + 2 → decoration RNG
seed + 3 → agent RNG
```

This design was intentional.

The reason is:

> Changing one generation subsystem should not unexpectedly alter every other generated subsystem.

The future experiment/checkpoint framework must take RNG state seriously.

Randomness is part of simulation state.

---

# 22. Current Clock

Current file:

```text
src/eidolon/core/clock.py
```

The current clock is simple:

```text
tick = 0
advance() → tick += 1
```

Future checkpoints must include the clock state.

---

# 23. Assets

Current assets are cartoonish and are not considered the final visual direction.

The user explicitly stated the goal is eventually **not to rely on the current cartoonish assets**.

Current assets are still present under:

```text
assets/
```

Do not treat them as the permanent visual identity of Eidolon.

---

# 24. Configuration Work Status

The configuration layer was considered complete enough to move on from after:

```text
28 tests passing
```

and successful normal project startup.

The user explicitly committed the completed configuration layer before moving to the experiment comparison work.

The remaining need is not to redesign `config.py`.

Instead, the experiment framework will use the existing configuration architecture properly.

---

# 25. Experiment Framework — Current Direction

The immediate feature being designed is the:

# Experiment Framework

The original idea was simply:

> compare two worlds.

That evolved into a general experimental infrastructure.

The user explicitly wanted to think beyond a temporary two-world comparison and design something suitable for very complex future worlds.

The framework must therefore support:

- two runs,
- N runs,
- controlled comparisons,
- independent replications,
- parameter sweeps,
- deterministic reproduction,
- checkpoints,
- metric sampling,
- event recording,
- comparisons,
- analysis,
- and reporting.

The framework must remain independent of the simulation.

---

# 26. Experiment Framework Documentation

The finalized design document has been created as:

```text
code_docs/EXPERIMENT_FRAMEWORK_DESIGN.md
```

A downloadable copy was also created in the previous chat as:

```text
EXPERIMENT_FRAMEWORK_DESIGN.md
```

That document is the authoritative design guide for implementation.

The fresh chat should treat it as the guiding architectural document.

---

# 27. Experiment Package

The intended future package structure is:

```text
src/eidolon/experiments/
├── __init__.py
├── spec.py
├── scenario.py
├── runner.py
├── checkpoint.py
├── metrics.py
├── result.py
├── comparison.py
├── analysis.py
└── reporting.py
```

There are intentionally nine functional modules, excluding `__init__.py`.

---

# 28. Why Nine Modules

The modules have deliberately separate responsibilities.

```text
spec.py
    What experiment should be run?

scenario.py
    What common universe are the runs based on?

runner.py
    How are runs executed?

checkpoint.py
    How is simulation state captured/restored?

metrics.py
    What is measured?

result.py
    What was the outcome of a run?

comparison.py
    What differs between results?

analysis.py
    What can we infer from results?

reporting.py
    How are results presented?
```

Do not collapse these into one giant experiment manager.

Do not create a separate module for every future feature unless the architecture genuinely requires it.

---

# 29. Experiment `spec.py`

This should define declarative experiment descriptions.

Conceptually:

```text
ExperimentSpec
├── identifier
├── name
├── description
├── scenario
├── runs
├── duration
├── sampling policy
├── requested metrics
└── event policy
```

Each individual condition is represented by something like:

```text
RunSpec
├── identifier
├── label
├── initialization overrides
├── runtime overrides
├── seed policy
└── metadata
```

The framework must support:

```text
2 runs
3 runs
10 runs
100 runs
```

without changing the architecture.

---

# 30. Experiment `scenario.py`

A scenario represents the common universe.

It owns an isolated `EidolonConfig`.

Conceptually:

```text
global CONFIG
    ↓
isolated config
    ↓
Scenario.config
```

The scenario must not mutate global `CONFIG`.

The scenario should not contain temporary run-specific settings.

---

# 31. Critical Configuration Rule for Experiments

The experiment framework must **not** create a second configuration hierarchy.

Do NOT create:

```text
ExperimentConfig
VariantConfig
ScenarioConfig
```

as separate replacements for `EidolonConfig`.

Instead:

```text
EidolonConfig
```

remains the canonical configuration model.

Experiments create isolated instances of it.

---

# 32. Configuration Isolation

The intended flow is:

```text
Global CONFIG
      ↓
isolated copy
      ↓
Scenario.config
      ↓
isolated copy
      ↓
Run overrides
      ↓
Effective EidolonConfig
```

Requirements:

- Run A must not mutate Run B.
- Run A must not mutate Scenario.
- Scenario must not mutate global CONFIG.
- Experiments must not mutate global CONFIG.

This is necessary for:

- reproducibility,
- parallel runs,
- deterministic comparisons,
- test isolation,
- future experiment scheduling.

---

# 33. Important Supporting Refactor

Current systems still have some direct dependencies on the global `CONFIG`.

The experiment framework requires experiment-sensitive systems to accept explicit configuration.

The architectural goal changes from:

```text
System
    ↓
global CONFIG
```

to:

```text
System
    ↓
EidolonConfig
```

Likely systems requiring this audit/refactor include:

```text
Simulation
FoodSystem
AgentGenerator
FoodGenerator
BiomeClassifier
vegetation density
AI decision functions
```

The normal application can still pass:

```text
CONFIG
```

The experiment runner will pass:

```text
run-specific isolated EidolonConfig
```

The behavior should remain identical when the same values are supplied.

---

# 34. Initialization vs Runtime Overrides

This is one of the most important concepts in the experiment framework.

## Initialization-affecting parameters

Examples:

```text
world width
world height
terrain noise
biome thresholds
vegetation density
initial food
initial population
starting agent configuration
generation seed
```

Changing these can change the initial state.

---

## Runtime-affecting parameters

Examples:

```text
food growth
energy drain
AI weights
future reproduction rules
future mutation parameters
future runtime climate behavior
```

These can potentially change the trajectory while keeping the same initial state.

---

# 35. Why Initialization vs Runtime Matters

Example:

```text
same initial state
+
food growth = 1.0
vs
food growth = 2.0
```

is a controlled comparison.

But:

```text
world width = 30
vs
world width = 50
```

requires separate initialization.

The framework must therefore understand whether a requested override is compatible with a shared checkpoint.

It must fail early rather than silently creating a misleading comparison.

---

# 36. Experiment Initialization Modes

At minimum:

```text
SHARED_CHECKPOINT
```

and:

```text
INDEPENDENT_INITIALIZATION
```

---

## Shared Checkpoint

Used when runs should start from exactly the same state.

Conceptually:

```text
Initial State
     │
 ┌───┴───┐
 ▼       ▼
Run A   Run B
```

Best for controlled causal comparisons.

---

## Independent Initialization

Each run generates its own initial state.

Useful for:

- different seeds,
- different worlds,
- replication,
- robustness analysis,
- initialization experiments.

---

# 37. Checkpoints

`checkpoint.py` represents a restorable simulation state.

It must NOT simply become:

```python
copy.deepcopy(simulation)
```

as the permanent architecture.

The abstraction should allow future implementation using:

- serialization,
- structural copying,
- copy-on-write,
- immutable shared state,
- optimized binary state,
- or another strategy.

The public API must remain independent of the implementation.

---

# 38. Checkpoint Contents

Current/future checkpoint state should conceptually include:

```text
World
Agents
Simulation clock
Runtime system state
Simulation RNG state
Relevant subsystem RNG states
```

As Eidolon grows, this may expand to:

```text
climate
water
soil
flora
fauna
agent traits
agent memory
relationships
settlements
culture
event queues
system states
RNG states
```

The checkpoint abstraction must be capable of growing with the simulation.

---

# 39. Snapshot vs Checkpoint

These are intentionally different.

## Snapshot

Observation:

```text
tick = 5000
population = 47
food = 182
average_energy = 61.2
```

Used for:

- metrics,
- graphs,
- analysis,
- reporting.

## Checkpoint

Restorable simulation state.

Used for:

- branching,
- deterministic replay,
- reproducibility,
- future persistence.

Do not confuse them.

---

# 40. Checkpoint Branching

Desired architecture:

```text
               Checkpoint
               /        \
              /          \
          Run A          Run B
       config A        config B
```

Each branch must receive independent mutable state.

Mutating Run A must not mutate Run B.

---

# 41. `runner.py`

The runner executes a `RunSpec`.

Responsibilities:

1. resolve effective configuration,
2. validate it,
3. create or restore initial state,
4. create Simulation,
5. execute ticks,
6. sample metrics,
7. collect optional events,
8. finalize,
9. return `RunResult`.

The runner must NOT contain domain-specific logic such as:

```text
if food experiment...
if mutation experiment...
if reproduction experiment...
```

The runner should be generic.

---

# 42. `metrics.py`

Metrics are read-only observations of simulation state.

Initial categories:

## World

```text
world dimensions
total food
vegetation coverage
biome distribution
```

## Population

```text
alive population
total population
average age
deaths
```

## Agent state

```text
average energy
average hunger
```

Future:

```text
births
reproduction rate
trait distributions
trait variance
resource pressure
population density
social connectivity
communication
culture
```

---

# 43. Metric Sampling

The framework should support:

```text
every tick
every 10 ticks
every 100 ticks
final state only
```

Default behavior should avoid storing every complete world state.

A metric series conceptually looks like:

```text
[
    (tick_0, value_0),
    (tick_100, value_1),
    (tick_200, value_2),
]
```

---

# 44. `result.py`

A `RunResult` should be independent from a live `Simulation`.

It should retain:

```text
experiment ID
run ID
scenario ID
run label
effective configuration
seed information
initial-state summary
final-state summary
metric series
final metrics
events if enabled
execution status
error information
```

The result should remain usable after the simulation is destroyed.

---

# 45. Execution Status

At minimum:

```text
COMPLETED
FAILED
CANCELLED
```

A failed run should preserve useful metadata.

One failed run must not automatically erase successful runs.

---

# 46. `comparison.py`

Comparison operates on completed `RunResult` objects.

It must support:

```text
A vs B
A vs B vs C
A vs B vs C vs D
```

Possible calculations:

```text
absolute difference
relative difference
percentage difference
final-state difference
trajectory difference
```

Baseline is optional.

The underlying model must not assume one baseline and one variant.

---

# 47. `analysis.py`

Comparison asks:

> What is different?

Analysis asks:

> What can we infer from a collection of runs?

Initial analysis can support:

```text
mean
median
minimum
maximum
range
variance
standard deviation
```

Later it can support:

- replicated experiments,
- distributions,
- effect sizes,
- robustness,
- parameter sweeps,
- multi-factor experiments.

---

# 48. `reporting.py`

Reporting consumes:

```text
RunResult
Comparison
Analysis
```

It must not inspect live simulations.

Initial target is a terminal-friendly report.

Future targets:

```text
JSON
CSV
graphs
HTML
experiment dashboards
```

---

# 49. Events

Events are a future observability layer.

Examples:

```text
AgentBorn
AgentDied
FoodDepleted
ReproductionAttempted
ReproductionOccurred
MutationOccurred
SettlementFounded
ConflictOccurred
TradeOccurred
```

Metrics answer:

> What happened?

Events help answer:

> When did it happen?

and eventually:

> What sequence of events caused it?

Event collection should be optional because event volume may become large.

---

# 50. Reproducibility Model

A reproducible run conceptually depends on:

```text
seed
+
effective configuration
+
initial state
+
simulation code version
=
reproducible run
```

Same:

```text
initial state
configuration
seed
code
```

should produce the same trajectory whenever the simulation is deterministic.

Different seeds should be treated as independent stochastic replications.

---

# 51. Controlled Comparison Model

Preferred workflow:

```text
ExperimentSpec
      ↓
Scenario
      ↓
Resolve Scenario Config
      ↓
Generate Initial State
      ↓
Checkpoint
      ↓
      ┌─────────────────────┐
      │                     │
      ▼                     ▼
    Run A                 Run B
  config A               config B
      │                     │
      ▼                     ▼
 Result A                Result B
      │                     │
      └─────────┬───────────┘
                ▼
            Comparison
                ↓
             Analysis
                ↓
             Report
```

---

# 52. Independent Replication Model

Example:

```text
Condition A:
    seed 1
    seed 2
    seed 3
    seed 4

Condition B:
    seed 1
    seed 2
    seed 3
    seed 4
```

Each run gets independent initialization.

The results can later be grouped by experimental condition.

---

# 53. N-Run Requirement

The architecture must never be hardcoded around:

```text
baseline
variant
```

Two runs are only the smallest useful case.

The framework should naturally support:

```text
Run 1
Run 2
Run 3
...
Run N
```

This is important for future:

- parameter sweeps,
- replication,
- statistical analysis,
- multi-factor experiments.

---

# 54. Parameter Sweeps

Future example:

```text
food growth:
0.5
1.0
1.5
2.0
3.0
```

becomes multiple `RunSpec`s.

No new experiment engine should be required.

Similarly:

```text
mutation rate:
0.00
0.01
0.02
0.05
0.10
```

should simply create multiple conditions.

---

# 55. Multi-Factor Experiments

Future:

```text
food growth:
    1.0
    2.0

mutation:
    0.01
    0.05
```

creates:

```text
1.0 / 0.01
1.0 / 0.05
2.0 / 0.01
2.0 / 0.05
```

These are ordinary runs with different effective configurations.

---

# 56. Future Agent Experiments

Once the proper agent phenotype exists, the experiment system should support:

```text
mutation disabled
vs
mutation enabled
```

or:

```text
narrow trait distribution
vs
wide trait distribution
```

or:

```text
different metabolic traits
```

without redesigning the experiment framework.

---

# 57. Future Civilization Experiments

Much later:

```text
communication range
group formation
cooperation
settlement conditions
trade
cultural transmission
```

should be experiment variables rather than reasons to redesign the framework.

---

# 58. Renderer Independence

Experiments must be headless.

Running an experiment must NOT require:

```text
Pygame
window
assets
renderer
```

Rendering is presentation.

Simulation correctness must not depend on rendering.

---

# 59. Future Experiment Observatory

Eventually the existing World Observatory UI could expose experiment results.

Potential interface:

```text
Experiment Observatory
│
├── experiment metadata
├── active configuration
├── run selector
├── population graph
├── food graph
├── energy graph
├── trait distributions
├── event timeline
├── parameter comparison
└── world snapshots
```

This should consume experiment results rather than become coupled to the experiment engine.

---

# 60. Non-Goals

The experiment framework must NOT become:

- simulation logic,
- agent logic,
- world generation,
- biology,
- renderer,
- UI interaction,
- resource authority,
- or domain mechanics.

It orchestrates and observes simulations.

It does not become the simulation.

It also does not replace `config.py`.

---

# 61. Current Experiment Implementation Status

Important:

**The experiment framework has been designed but has NOT yet been fully implemented.**

The current state is:

```text
Configuration layer
    ✓ completed

Rendering/observability UI
    ✓ implemented

Experiment architecture
    ✓ designed
    ✓ documented

Experiment Python package
    ✗ not yet fully implemented

Checkpoint system
    ✗ not yet implemented

RunResult system
    ✗ not yet implemented

Comparison engine
    ✗ not yet implemented

Analysis engine
    ✗ not yet implemented

Experiment reporting
    ✗ not yet implemented
```

The next work should therefore be implementation of the documented experiment framework.

Do not treat the framework as already complete.

---

# 62. Latest Experiment Design Document

The authoritative design document is:

```text
code_docs/EXPERIMENT_FRAMEWORK_DESIGN.md
```

It was created as a single Markdown document and contains the full design.

Use it as the implementation guide.

The user explicitly wanted this feature designed thoroughly before code was written.

---

# 63. Current Immediate Next Step

The next step is:

> **Implement the Experiment Framework according to `EXPERIMENT_FRAMEWORK_DESIGN.md`.**

Before writing code, inspect the current versions of the relevant source files, especially:

```text
src/eidolon/config.py
src/eidolon/core/simulation.py
src/eidolon/core/clock.py
src/eidolon/core/food_system.py
src/eidolon/agents/agent.py
src/eidolon/generation/agent_generator.py
src/eidolon/generation/world_generator.py
src/eidolon/generation/food_generator.py
src/eidolon/generation/biome_classifier.py
src/eidolon/generation/vegetation_density.py
src/eidolon/ai/decision.py
src/eidolon/ai/perception.py
src/eidolon/main.py
```

Also inspect relevant existing tests before deciding where new tests belong.

Do not rely on potentially stale versions from an older chat if the user can provide current files.

---

# 64. First Implementation Principle

Do not immediately write all nine files blindly.

First make the existing configuration dependency architecture compatible with experiments.

The key change is:

```text
global CONFIG
```

must stop being a hidden dependency inside experiment-sensitive simulation systems.

The normal application can continue to do:

```text
Simulation(config=CONFIG)
```

while experiments can do:

```text
Simulation(config=isolated_run_config)
```

This is the foundation for correct experiment isolation.

---

# 65. Expected Implementation Order

The architecture should be implemented in dependency order rather than arbitrary file order.

Recommended order:

```text
1. Explicit EidolonConfig dependency refactor
        ↓
2. Configuration isolation / override utilities
        ↓
3. Scenario + RunSpec / ExperimentSpec
        ↓
4. Checkpoint representation
        ↓
5. RunResult
        ↓
6. Metrics
        ↓
7. Runner
        ↓
8. Comparison
        ↓
9. Analysis
        ↓
10. Reporting
        ↓
11. Full experiment tests
```

This is an implementation dependency order, not a "version" system.

The user does not want artificial V1/V2/V3 releases.

---

# 66. Important Warning About Checkpoints

Do not implement checkpointing as a casual:

```python
copy.deepcopy(simulation)
```

and consider the feature finished.

A temporary internal implementation may use copying if absolutely necessary while the abstraction remains clean, but the public model must represent:

```text
Checkpoint
```

as a first-class concept.

The future world may become too large for naive deep copies.

---

# 67. Important Warning About Agent Traits

Do not jump directly from the current simple Agent class into reproduction.

The user wants:

```text
proper traits
    ↓
variation
    ↓
physiology
    ↓
reproduction
    ↓
inheritance
    ↓
mutation
```

Traits should be designed as a coherent biological phenotype system rather than a pile of unrelated fields.

The experiment framework should be completed enough that it can later measure those traits and evolutionary outcomes.

---

# 68. Agent Biology Long-Term Direction

Eventually an agent should have a meaningful distinction between:

```text
Identity
    id

State
    position
    energy
    hunger
    age
    alive

Phenotype
    inherited biological traits

Physiology
    derived functional properties

Memory
    recent positions
    future episodic/semantic/etc. memory

Psychology
    drives
    preferences
    future personality-like dimensions

Decision system
    perception
    utility
    planning

Lineage
    parents
    ancestry
    offspring

Reproduction
    reproductive state
    mate selection
    offspring creation

Mutation
    inherited variation
```

This is a future architecture direction, not something that should be shoved into the current prototype all at once.

---

# 69. Testing Philosophy

Every architectural layer should have tests.

For experiments, especially test:

```text
configuration isolation
determinism
checkpoint restoration
checkpoint independence
shared initial state
independent initialization
N-run execution
metric sampling
result independence
comparison math
failure handling
```

A feature should not be considered complete because the UI appears to work.

Headless tests are especially important.

---

# 70. Normal Run Must Continue Working

After experiment work, this must still work:

```powershell
python -m eidolon.main
```

The normal application should:

1. load global `CONFIG`,
2. validate it,
3. generate world,
4. generate resources,
5. generate agents,
6. create simulation,
7. display the World Observatory,
8. run normally.

The experiment framework must not be required for normal operation.

---

# 71. Useful Commands

Normal launch:

```powershell
python -m eidolon.main
```

Run all tests:

```powershell
python -m pytest
```

Run one test file:

```powershell
python -m pytest tests\test_config.py
```

Run a specific test:

```powershell
python -m pytest tests\path\to\test_file.py::test_name
```

Check Git:

```powershell
git status
```

View recent commits:

```powershell
git log --oneline --decorate -10
```

---

# 72. Current Repository Discovery Command

To show source files while excluding virtual environments/cache:

```powershell
Get-ChildItem -Recurse -File |
    Where-Object {
        $_.FullName -notmatch '\\(\.git|\.venv|venv|__pycache__|\.pytest_cache|node_modules)\\'
    } |
    ForEach-Object {
        $_.FullName.Substring((Get-Location).Path.Length + 1)
    }
```

This was previously used successfully to inspect the repository.

---

# 73. What Has Been Deliberately Avoided

The project has intentionally NOT yet implemented:

```text
complex agent traits
reproduction
inheritance
mutation
advanced psychology
advanced memory
social behavior
culture
civilization
```

The reason is architectural sequencing.

The project first established:

```text
world
generation
resources
simple agents
simple needs
simple AI
configuration
observability
```

The next major infrastructure layer is experimentation.

Then biological agent architecture can be built on top of a system capable of measuring and comparing its consequences.

---

# 74. Overall Roadmap

The broad long-term direction is:

```text
CURRENT
│
├── World
├── Terrain
├── Biomes
├── Flora
├── Food
├── Simple agents
├── Simple needs
├── Simple AI
├── Configuration
├── Rendering
└── Observatory UI
        │
        ▼
NEXT
│
├── Experiment Framework
├── Checkpoints
├── Metrics
├── Comparisons
└── Reproducibility
        │
        ▼
THEN
│
├── Agent phenotype
├── Trait variation
├── Physiology
├── Reproduction
├── Inheritance
└── Mutation
        │
        ▼
LATER
│
├── Memory
├── richer psychology
├── planning
├── communication
├── social behavior
├── culture
└── civilization
```

This is not a rigid release/version schedule.

It is the dependency direction of the architecture.

---

# 75. Design Principle for Future Chats

When continuing Eidolon:

## Think before coding.

For a significant new subsystem:

```text
requirements
    ↓
architecture
    ↓
file responsibilities
    ↓
data flow
    ↓
edge cases
    ↓
tests
    ↓
implementation
```

Do not start by adding fields and functions until the model is understood.

---

# 76. Final Current-State Summary

At the moment of this handoff:

```text
Eidolon world generation          ✓
Biome system                      ✓
Vegetation/food generation        ✓
Decoration generation             ✓
Simple agent generation           ✓
Simple needs                      ✓
Simple food-seeking AI            ✓
Configuration architecture       ✓
Configuration validation          ✓
Pygame rendering layer            ✓
World Observatory UI              ✓
Testing with pytest               ✓
Experiment framework design       ✓
Experiment design documentation   ✓

Experiment implementation         NEXT
Agent phenotype design            AFTER EXPERIMENT FOUNDATION
Reproduction                      LATER
Inheritance                       LATER
Mutation                          LATER
Advanced psychology               LATER
Social/cultural systems           LATER
Civilization                      LATER
```

The immediate architectural objective is therefore:

> **Build the experiment framework cleanly, using the existing `EidolonConfig` architecture rather than creating a second configuration system, and make it capable of controlled shared-checkpoint comparisons, independent replications, metrics, results, comparison, analysis, and reporting.**

After that foundation is stable, return to the agent system and design the biological phenotype/trait architecture properly before implementing reproduction, inheritance, and mutation.
