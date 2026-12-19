# Eidolon — Agent Architecture & Biological Systems Plan

## Status

**Planning document — source of truth before implementation.**

This document defines the intended architecture for Eidolon's agent system from the current simple-agent implementation through future biology, physiology, psychology, memory, planning, communication, social behavior, culture, and civilization.

The purpose is to make the agent foundation correctly once, then build future layers on top of stable contracts instead of repeatedly redesigning `Agent`.

---

# 1. Purpose

Eidolon is a systems-first multi-agent world simulation. Agents are not intended to be scripted characters with progressively more features attached to one class. They are intended to be organisms whose higher-level behavior emerges from lower-level state and rules.

The long-term causal direction remains:

```text
physics
  ↓
biology
  ↓
physiology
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

The agent architecture must therefore preserve causal separation between:

- relatively stable biological characteristics;
- transient biological state;
- environmental perception;
- internal drives and physiology;
- cognition and memory;
- decision-making;
- social and cultural state.

The architecture must support experimentation, deterministic reproduction, checkpointing, inspection, replay, future inheritance, and future statistical analysis without requiring another foundational redesign.

---

# 2. Current Eidolon Agent State

At the time this document is written, Eidolon's agent is intentionally simple.

The current `Agent` contains roughly:

```text
Agent
├── id
├── position
├── energy
├── hunger
├── age
├── vision_radius
├── recent_positions
├── alive
└── config
```

The current runtime flow is approximately:

```text
Simulation.step()
    ↓
food growth
    ↓
update agent needs
    ↓
perceive visible food
    ↓
choose a food target
    ↓
move toward target / wander
    ↓
eat
    ↓
advance clock
```

The current population configuration also owns several values that are currently treated as direct agent properties, including starting energy, starting hunger, starting age, starting vision radius, and recent-memory capacity.

This is sufficient for the current simple-agent stage but is not the final biological architecture.

---

# 3. Core Architectural Decision

## 3.1 Do not turn `Agent` into a god object

The `Agent` class must not progressively accumulate every future biological, psychological, social, and cultural attribute.

Avoid a future class such as:

```text
Agent
├── metabolism
├── speed
├── strength
├── vision
├── memory
├── beliefs
├── goals
├── relationships
├── culture
├── reputation
├── language
├── settlement
├── trade_preferences
├── political_preferences
└── hundreds of other fields
```

That structure would make every new subsystem depend directly on one giant object and would make inheritance, checkpointing, testing, and reasoning increasingly difficult.

Instead, `Agent` is the individual entity that composes smaller domain-specific layers.

## 3.2 Core composition

The intended near-term model is:

```text
Agent
│
├── Identity
├── Phenotype
└── Mutable State
```

Later this expands to:

```text
Agent
│
├── Identity
├── Phenotype
├── Physiology / State
├── Memory
├── Psychology
├── Decision State
├── Social State
└── Cultural State
```

Not every layer needs to become a separate Python object immediately. The important rule is ownership and dependency separation.

---

# 4. Identity, Phenotype, and State

This distinction is foundational.

## 4.1 Identity

Identity answers:

> Which individual is this?

Current identity is simply the agent ID.

Future identity metadata may include:

```text
individual ID
birth tick
parent IDs
lineage ID
creation reason
```

Identity is not a biological trait and should not be used as a shortcut for heredity.

## 4.2 Phenotype

Phenotype answers:

> What kind of organism is this biologically?

Examples:

```text
vision capability
metabolic rate
feeding efficiency
movement efficiency
body size
sensory thresholds
```

Phenotype values should generally be:

- explicit and typed;
- stable over an individual's lifetime unless a future biological process explicitly changes them;
- suitable for inheritance later;
- suitable for mutation later;
- inspectable;
- serializable/checkpointable;
- generated deterministically from experiment-controlled randomness.

## 4.3 Mutable state

State answers:

> What is happening to the individual right now?

Examples:

```text
position
energy
hunger
age
alive
recent movement
current target
current action
```

State changes every simulation tick.

The same phenotype can exist in many different transient states.

---

# 5. Phenotype Architecture

## 5.1 First implementation scope

The first biological implementation should intentionally contain only traits that have immediate causal effects in the current simulation.

Initial phenotype:

```text
Phenotype
├── Sensory
│   └── vision_radius
│
├── Metabolic
│   └── metabolic_rate
│
└── Feeding
    └── feeding_efficiency
```

These three traits are sufficient to establish the architecture.

Do not add traits merely to make the phenotype look biologically rich. Every implemented trait should have a clear path into simulation behavior.

## 5.2 Why these traits

### Vision radius

Current behavior already has a vision radius. This becomes a phenotype trait with a direct path:

```text
vision_radius
    ↓
perception range
    ↓
visible food
    ↓
decision
```

### Metabolic rate

Current energy drain is globally configured. Future physiology should calculate individual energy expenditure as a function of the global biological rule and the individual's metabolic phenotype.

Conceptually:

```text
base energy drain
        ×
metabolic rate
        ↓
individual energy expenditure
```

### Feeding efficiency

Food consumption already changes hunger and energy. Feeding efficiency becomes a biological modifier in that path.

Conceptually:

```text
food consumed
      ×
feeding efficiency
      ↓
physiological benefit
```

These effects create actual selection pressure later.

---

# 6. Phenotype Must Be Explicitly Typed

Do not use a generic dictionary such as:

```python
traits = {
    "speed": 1.2,
    "vision": 4,
    "metabolism": 0.9,
}
```

A dictionary loses type clarity, makes validation weaker, and makes the later inheritance/mutation system harder to reason about.

Prefer a typed model such as:

```text
Phenotype
├── vision_radius
├── metabolic_rate
└── feeding_efficiency
```

If the phenotype later becomes large, it can be split into typed sub-models:

```text
Phenotype
├── SensoryTraits
├── MetabolicTraits
├── FeedingTraits
└── LocomotionTraits
```

That decomposition should happen only when actual complexity warrants it.

---

# 7. Phenotype Immutability

Phenotype should conceptually be immutable after agent creation.

Do not let ordinary simulation systems mutate it directly during a tick.

Correct model:

```text
parent phenotype
       ↓
reproduction / inheritance / mutation
       ↓
new phenotype
       ↓
offspring
```

Incorrect model:

```text
agent.phenotype.metabolic_rate += 0.1
```

This matters for:

- deterministic checkpoints;
- reproducible experiments;
- reasoning about inheritance;
- preventing accidental state corruption;
- future evolutionary analysis.

If the future biology layer introduces lifetime physiological adaptation, that should generally be represented as mutable physiological state or a deliberately modeled plasticity mechanism, not as silent mutation of the inherited phenotype.

---

# 8. Genotype Is Future, Not Current

The first phenotype implementation should **not** create a complete genotype/allele system.

The intended long-term direction is:

```text
Genotype
   ↓ expression
Phenotype
   ↓
Physiology
```

But genotype, inheritance, and mutation require decisions about:

- inheritance mechanics;
- sexual/asexual reproduction;
- trait distributions;
- mutation operators;
- dominance/recessivity if applicable;
- recombination;
- mutation rates;
- genetic identity;
- selection accounting.

Those should be designed only when reproduction is the next actual subsystem.

The key requirement now is that the phenotype API is stable enough that a future genotype system can construct it without forcing a rewrite of the agent architecture.

---

# 9. Configuration Architecture

`EidolonConfig` remains the single canonical configuration model.

We must not create a parallel `AgentConfig`, `PhenotypeConfig`, or `BiologyExperimentConfig` hierarchy that competes with it.

The conceptual configuration structure should evolve toward:

```text
EidolonConfig
│
├── world
├── terrain
├── biome
├── vegetation
├── population
├── phenotype
├── physiology
├── needs
├── ai
└── run
```

The exact grouping may evolve, but there remains one canonical `EidolonConfig`.

## 9.1 Population configuration

Population configuration should primarily describe population-level initialization concerns such as:

```text
initial spawn probability
initial population limit
```

## 9.2 Phenotype configuration

Phenotype configuration should describe the distributions/defaults used to create initial phenotypes.

Conceptually:

```text
PhenotypeConfig
├── vision
├── metabolism
└── feeding
```

Each trait definition should eventually support enough information to control:

```text
minimum
maximum
initial distribution
```

without requiring the agent generator to know distribution mathematics.

## 9.3 Physiology configuration

Physiology configuration describes global biological rules, not inherited individual traits.

Examples:

```text
base energy expenditure
hunger increase
maximum hunger
maximum energy
energy value of food
```

The individual phenotype modifies these global rules.

---

# 10. Phenotype Generation

Phenotype creation should not be buried in `AgentGenerator`.

The intended responsibility is:

```text
PhenotypeFactory
    ↓
produce Phenotype
    ↓
AgentGenerator
    ↓
Agent
```

The generator should be responsible for population placement/spawning, while phenotype creation should be a distinct responsibility.

## 10.1 Why this matters

Later we need to support:

```text
initial random phenotype
parent-derived phenotype
mutation-adjusted phenotype
fixed phenotype for testing
experimental phenotype distribution
```

All of these should produce the same typed `Phenotype` object.

## 10.2 Deterministic random streams

Phenotype generation must have a distinct random stream from population placement.

Conceptually:

```text
Experiment seed
│
├── world RNG
├── food RNG
├── decoration RNG
├── population placement RNG
└── phenotype RNG
```

This prevents adding or changing one phenotype trait from silently changing which tiles spawn agents.

It also preserves reproducibility and clean experimental attribution.

---

# 11. Trait Distribution Architecture

The first implementation should use a simple deterministic distribution model.

The architecture should allow future support for:

```text
fixed value
uniform distribution
normal distribution
truncated normal distribution
empirical distribution
```

without placing that logic in `AgentGenerator`.

The first implementation does not need all of these. The interface only needs to avoid making future expansion painful.

---

# 12. Physiology Layer

The next major boundary after phenotype is physiology.

Physiology answers:

> How do the organism's biological characteristics interact with the world to produce current bodily state?

Conceptually:

```text
Environment
     │
     ▼
PhysiologySystem
     ▲
     │
 Phenotype
     │
     ▼
Current state
```

The first implementation should extract the currently hardcoded biological effects from `Simulation` into a clear physiology responsibility.

## 12.1 Energy

Current behavior is approximately:

```text
energy -= configured_energy_drain
```

Future behavior should be conceptually:

```text
base expenditure
       ×
metabolic phenotype
       ↓
energy expenditure
       ↓
agent.energy
```

The exact formula should be chosen during implementation and covered by tests.

## 12.2 Hunger

Hunger is transient state, not phenotype.

The phenotype may affect how quickly an individual responds to food or energy shortage, but current hunger remains mutable state.

## 12.3 Feeding

The current food system should remain authoritative over resource consumption.

The physiology layer should apply biological consequences to the agent rather than duplicating world-resource ownership.

Conceptually:

```text
FoodSystem
    ↓ consumed amount
Physiology
    ↓ phenotype-adjusted benefit
Agent state
```

---

# 13. Keep Resource Authority Outside the Agent

An agent must not own world food.

The agent requests/consumes resources through world systems.

This preserves:

```text
World / FoodSystem
    = resource authority

Agent / Physiology
    = biological consequence
```

That separation becomes increasingly important when resources later include:

- water;
- nutrients;
- shelter;
- tools;
- social resources;
- trade goods.

---

# 14. Perception Layer

Perception should consume phenotype capabilities rather than store duplicate trait values.

Current system:

```text
Agent.vision_radius
    ↓
find_visible_food()
```

Target system:

```text
Agent.phenotype.vision_radius
    ↓
PerceptionSystem
    ↓
perceptual observations
```

Perception should return observations, not directly decide actions.

Current `VisibleFood` is already moving toward that separation.

Future perception may produce:

```text
visible resources
visible agents
terrain features
hazards
social signals
memory cues
```

but perception should remain observational.

---

# 15. Decision-Making Layer

Decision-making consumes perception plus current internal state.

It should not directly inspect raw world data whenever a perception layer exists.

Long-term flow:

```text
World
 ↓
Perception
 ↓
Agent internal state
 ↓
Decision system
 ↓
Action
```

The current food-targeting logic is simple, but the architecture should allow future utility/goal systems without coupling decisions to world internals.

---

# 16. Action / Movement Layer

Movement is currently simple and discrete.

Do not introduce speed, acceleration, body size, or locomotion complexity merely because phenotype supports them.

Instead:

```text
Decision
 ↓
Action request
 ↓
Movement system
 ↓
World state
```

When locomotion traits are eventually justified, they can modify movement cost or capability through a controlled system.

This prevents the first phenotype implementation from accidentally changing the simulation's fundamental time model.

---

# 17. Agent State Model

The current mutable agent state should remain concise.

Near-term target:

```text
Agent
├── identity
├── phenotype
├── position
├── energy
├── hunger
├── age
├── recent_positions
└── alive
```

As cognition grows, state can expand through separate components rather than a flat field list.

Possible later state domains:

```text
PhysiologicalState
MemoryState
PsychologicalState
DecisionState
SocialState
CulturalState
```

The exact decomposition should be based on actual behavior complexity when those systems are implemented.

---

# 18. Memory

Memory is a later layer and must not be conflated with:

- recent movement history;
- observation history;
- phenotype;
- current decision state.

The current `recent_positions` deque is tactical movement state, not the long-term memory architecture.

Future memory should be able to store things such as:

```text
locations
resource experiences
agent encounters
social events
successful actions
negative outcomes
```

But memory architecture should be designed after phenotype/physiology is stable and before advanced planning/psychology is implemented.

---

# 19. Psychology

Psychology is a later layer that transforms physiological and perceptual inputs into internal motivation and preferences.

Conceptually:

```text
Physiology
   ↓
Drives / needs
   ↓
Psychology
   ↓
Motivational state
```

Psychology should not replace phenotype.

For example:

```text
metabolism
    = biological trait

hunger
    = physiological state

hunger sensitivity / preference
    = potential psychological parameter
```

This separation keeps the causal model intelligible.

---

# 20. Planning

Planning is a later cognitive layer.

Current agents choose one immediate target/action. That is not planning.

Future planning can consume:

```text
current state
perception
memory
psychology
world constraints
```

and produce an action sequence or goal hierarchy.

Planning must not be added merely as a larger `choose_food_target()` function.

It should become an explicit layer when the simulation actually requires multi-step behavior.

---

# 21. Communication

Communication should be modeled as information transfer, not direct shared state.

Long-term:

```text
Agent A
  ↓ signal
Environment / communication channel
  ↓
Agent B perception
  ↓
Agent B interpretation
```

This is important because communication should itself have costs, range limits, noise, and possible misunderstanding if those are part of the later design.

---

# 22. Social Behavior

Social behavior should emerge from individual rules rather than from a high-level `Society` controller commanding agents.

Possible future mechanisms:

```text
interaction
relationship formation
trust
cooperation
conflict
coalition
reciprocity
status
```

These should arise from individual perception, memory, psychology, and communication wherever practical.

---

# 23. Culture

Culture is not a field on an agent that says `culture = "X"`.

It should represent information/patterns that can spread, persist, mutate, or disappear through social processes.

Possible future forms:

```text
beliefs
norms
preferences
skills
symbols
conventions
shared practices
```

Culture should be modeled as a population-level emergent process with individual representations where necessary.

---

# 24. Civilization

Civilization remains the highest-level emergent layer.

It should not be directly encoded as:

```text
if population > X:
    civilization = True
```

Instead, it should emerge from lower-level systems such as:

```text
communication
social organization
cooperation
resource management
settlements
culture
trade
institutions
```

The agent architecture must therefore avoid shortcuts that make civilization a hardcoded top-level feature.

---

# 25. Reproduction

Reproduction is the first major future layer that depends directly on the phenotype architecture.

The intended flow is:

```text
Parent agent(s)
      ↓
reproductive eligibility
      ↓
reproduction process
      ↓
inheritance
      ↓
mutation
      ↓
offspring phenotype
      ↓
new Agent
```

Reproduction should not directly mutate a parent's phenotype.

The offspring should receive a newly constructed phenotype.

Reproduction itself should remain separate from `AgentGenerator`, because initial population generation and reproduction are conceptually different lifecycle processes.

---

# 26. Inheritance

Inheritance will eventually answer:

> How is parental biological information transferred to offspring?

The current phenotype representation must therefore be serializable and composable, but the first implementation should not prematurely decide all genetic mechanics.

Potential future models include:

```text
asexual copy + mutation
sexual recombination
trait-wise weighted inheritance
continuous trait interpolation
categorical inheritance
```

Those decisions belong to the reproduction/inheritance design pass.

---

# 27. Mutation

Mutation should operate during offspring phenotype creation, not as random modification of living adult phenotype.

Conceptually:

```text
parent phenotype
      ↓
inheritance
      ↓
mutation operator
      ↓
offspring phenotype
```

Mutation parameters should eventually be experiment-configurable so the experiment engine can compare:

```text
mutation disabled
mutation low
mutation high
```

without changing experiment architecture.

---

# 28. Checkpointing Requirements

The current experiment framework already supports checkpoints. The agent redesign must preserve that capability.

A checkpoint must eventually capture the full agent biological identity required for deterministic restoration, including at minimum:

```text
agent ID
position
phenotype
physiological state
age
alive state
short-term state
relevant RNG state outside the agent if applicable
```

A checkpoint must restore an independent agent graph.

Most importantly:

> A checkpoint must restore the individual's actual phenotype, not regenerate phenotype from the current global configuration.

Otherwise restoring an old experiment under modified configuration could silently change the biology of the archived world.

---

# 29. Metrics and Experiment Integration

The existing experiment framework already supports metrics. The agent architecture should expose biological observations cleanly.

Near-term metrics after phenotype implementation:

```text
agent.average_metabolic_rate
agent.average_vision_radius
agent.average_feeding_efficiency
agent.metabolic_rate_variance
agent.vision_distribution metrics
agent.feeding_efficiency_distribution metrics
```

Later:

```text
births
reproduction rate
trait variance
trait distributions
survival by phenotype
resource acquisition by phenotype
fitness proxies
mutation events
inheritance statistics
```

Metrics should remain read-only observers.

They should never mutate agent state.

---

# 30. Agent Inspection and Observability

The current Observatory already supports inspecting agent state. The future inspection model should expose biological and transient domains separately.

Conceptual inspector:

```text
AGENT #184

IDENTITY
ID: 184
Age: 37

PHENOTYPE
Vision Radius: 8
Metabolic Rate: 1.12
Feeding Efficiency: 0.93

PHYSIOLOGY
Energy: 63.2
Hunger: 21.4

BEHAVIOR
Current Action: SEEK_FOOD
Current Target: (14, 9)
```

When the browser Observatory eventually exists, this same logical model should power the web inspector.

The data model must therefore remain renderer-independent.

---

# 31. Pygame and Future Web Observatory

The agent model must not contain rendering-specific state.

Pygame should consume agent data.

Later a web client should consume the same simulation/inspection data.

Target relationship:

```text
                 Agent / Simulation Data
                          │
              ┌───────────┴───────────┐
              ▼                       ▼
       Pygame Observatory       Web Observatory
```

Neither frontend should become authoritative over simulation state.

This keeps the future web platform possible without rewriting the biological model.

---

# 32. Experiment Workspace Integration

The root-level `experiments/` directory remains the place where actual experiments are defined.

The biological implementation should make it possible to write experiments such as:

```text
vision comparison
metabolic variation
feeding efficiency comparison
population density
trait distribution width
```

Examples:

```text
same initial state
+ narrow phenotype distribution
vs
wide phenotype distribution
```

or:

```text
same rules
+ different initial phenotype seed
```

The experiment engine should not need to know that a trait is biological. It only manipulates and observes `EidolonConfig`, `RunSpec`, `RunResult`, and metrics.

This is a core architectural objective: biological experiments should be expressed through existing experiment abstractions rather than adding experiment-specific runner logic.

---

# 33. Parameter Classification

When a new biological parameter is introduced, classify it clearly.

## Initialization-sensitive

Examples:

```text
initial phenotype distribution
initial population probability
initial population limits
initial biological state
```

These belong in initialization overrides and are incompatible with shared-checkpoint branching when they change the checkpoint state.

## Runtime-sensitive

Examples:

```text
food growth rule
base energy cost
future mutation probability during reproduction
future interaction costs
```

These can be runtime overrides when changing them does not invalidate the common checkpoint.

This distinction allows causal experiments to remain scientifically meaningful.

---

# 34. Determinism Requirements

The agent architecture must preserve deterministic behavior whenever the same inputs are supplied.

For a deterministic run:

```text
seed
+
scenario
+
configuration
+
initial state
+
simulation logic

→
identical trajectory
```

Adding a new trait should not silently perturb unrelated random streams.

Therefore:

- population placement RNG and phenotype RNG remain separate;
- reproduction/mutation RNG should eventually be separate;
- checkpoint state must restore relevant RNG state;
- experiments must control the seed policy explicitly.

---

# 35. Validation Requirements

Every phenotype value must have explicit validation.

Examples:

```text
vision_radius > 0
metabolic_rate > 0
feeding_efficiency > 0
```

Exact bounds depend on the final model.

Validation belongs close to the phenotype/configuration boundary, not deep inside random simulation ticks.

Invalid configuration or phenotype definitions should fail early.

---

# 36. Test Strategy

The phenotype implementation must not rely solely on integration tests.

## Phenotype construction

Test:

```text
valid phenotype construction
invalid trait values
fixed distributions
random distributions
```

## Deterministic generation

Test:

```text
same seed → same phenotype sequence
same seed → same population phenotype distribution
```

## Variation

Test:

```text
different seeds can produce different phenotype values
```

without requiring exact random values.

## Trait effects

Test each causal pathway directly:

```text
higher metabolism → greater energy expenditure
higher feeding efficiency → greater physiological benefit
higher vision → larger perception range
```

## Checkpoint

Test:

```text
capture phenotype
restore
phenotype identical
mutating one restored branch doesn't affect another
```

## Regression

Existing simple-agent behavior should continue to work where the new biology does not intentionally alter it.

## Experiments

Test that trait differences can be manipulated through the existing experiment framework without changing global `CONFIG`.

---

# 37. Implementation Boundaries

The first biological implementation should modify only what is necessary to establish the phenotype/physiology foundation.

Expected areas of change:

```text
src/eidolon/agents/agent.py
src/eidolon/agents/phenotype.py
src/eidolon/agents/physiology.py
src/eidolon/config.py
src/eidolon/generation/agent_generator.py
src/eidolon/core/simulation.py
src/eidolon/ai/perception.py
src/eidolon/ai/decision.py
src/eidolon/experiments/checkpoint.py
src/eidolon/experiments/metrics.py
```

Potential rendering/interface changes should happen only when necessary to preserve or improve current inspection behavior.

Do not modify reproduction, culture, social systems, or web infrastructure in this pass.

---

# 38. Intended File Responsibilities

Near-term:

```text
agents/
├── agent.py
│   └── individual composition and current state
│
├── phenotype.py
│   └── immutable biological characteristics
│
└── physiology.py
    └── biological transformation of phenotype + environment into state changes
```

Existing systems retain their domain responsibilities:

```text
generation/agent_generator.py
    = population initialization and placement

a i/perception.py
    = observations from the world

a i/decision.py
    = choosing actions from observations and internal state

core/simulation.py
    = simulation orchestration and tick order

core/food_system.py
    = world resource authority
```

The goal is not to remove every responsibility from `Simulation`; it is to prevent domain-specific biological formulas from accumulating there.

---

# 39. Tick Order After Phenotype

The first implementation should preserve the current overall tick order unless the biology design proves a different order necessary.

Target conceptual order:

```text
Simulation Tick
    │
    ▼
World/resource updates
    │
    ▼
Physiology update
    │
    ├── energy expenditure
    ├── hunger progression
    ├── ageing
    └── death checks
    │
    ▼
Perception
    │
    ▼
Decision
    │
    ▼
Action / movement
    │
    ▼
Resource interaction
    │
    ▼
Clock advance
```

The exact final order of eating versus movement versus physiology should be preserved from current behavior unless there is a deliberate biological reason to change it, and any intentional change must be tested.

---

# 40. No Hidden High-Level Behavior

The following should not be hardcoded into the agent architecture:

```text
if intelligent:
    create civilization

if social:
    form society

if hungry:
    cooperate
```

Instead, higher-level outcomes must emerge from lower-level mechanisms.

The phenotype layer is therefore not a place to encode future civilization traits prematurely.

---

# 41. Future Execution Order

This is the planned dependency order for the agent-related portion of Eidolon.

It is **not** a V1/V2/V3 release plan. It describes architectural dependency.

```text
CURRENT
│
├── simple agent state
├── simple needs
├── simple food-seeking behavior
└── experiment framework
        │
        ▼
PHENOTYPE FOUNDATION
│
├── typed Phenotype
├── deterministic phenotype generation
├── phenotype configuration
├── initial trait distributions
└── trait observability
        │
        ▼
PHYSIOLOGY
│
├── phenotype-driven energy expenditure
├── phenotype-driven feeding effects
├── clean physiological state ownership
└── biological metrics
        │
        ▼
REPRODUCTION FOUNDATION
│
├── reproductive lifecycle
├── offspring creation
└── population lifecycle accounting
        │
        ▼
INHERITANCE
│
├── parent → offspring trait transfer
├── inheritance policy
└── lineage metadata
        │
        ▼
MUTATION
│
├── mutation operators
├── mutation rates
└── evolutionary experiments
        │
        ▼
MEMORY
│
├── long-term memory model
├── memory formation
└── memory retrieval
        │
        ▼
RICHER PSYCHOLOGY
│
├── drives
├── preferences
├── internal motivational state
└── individual behavioral variation
        │
        ▼
PLANNING
│
├── goals
├── multi-step planning
└── plan execution
        │
        ▼
COMMUNICATION
│
├── signals
├── communication constraints
└── interpretation
        │
        ▼
SOCIAL BEHAVIOR
│
├── relationships
├── cooperation
├── conflict
├── groups
└── social structure
        │
        ▼
CULTURE
│
├── shared information
├── norms
├── traditions
└── cultural transmission
        │
        ▼
CIVILIZATION
│
├── settlements
├── institutions
├── trade
├── infrastructure
└── emergent large-scale organization
```

The experiment engine remains available throughout this progression and should be used to evaluate each new layer rather than waiting until the end.

---

# 42. When Code Should Be Written

The immediate next code task is the **phenotype foundation**.

Before implementing it, the following design decisions must be fixed:

1. Exact phenotype fields.
2. Exact value domains and validation.
3. Exact initial distributions.
4. Exact RNG separation.
5. Exact config ownership.
6. Exact physiology effects.
7. Exact compatibility behavior for current `Agent` consumers.
8. Exact checkpoint representation.
9. Exact metrics.
10. Exact tests.

Once those are fixed, implementation should be completed as one coherent change rather than introducing a temporary trait system that will later be replaced.

---

# 43. What Is Explicitly Deferred

The following must not be implemented merely because the architecture mentions them:

```text
full genotype system
sexual reproduction
complex inheritance
mutation
adaptive plasticity
long-term memory
advanced cognition
planning
communication
social networks
culture
civilization
```

They are planned architectural consumers of the phenotype foundation, not part of the immediate implementation.

---

# 44. Acceptance Criteria for the Phenotype Foundation

The phenotype foundation is complete when:

```text
1. Agent owns an explicit phenotype.
2. Phenotype is typed and validated.
3. Phenotype is separated from transient agent state.
4. Initial phenotype generation is deterministic under controlled seeds.
5. Population placement randomness and phenotype randomness are separate.
6. Existing agent behavior remains correct.
7. Vision is sourced from phenotype rather than duplicate state.
8. Metabolism has a tested causal effect on physiology.
9. Feeding efficiency has a tested causal effect on physiology.
10. Phenotype is checkpointed and restored exactly.
11. Global CONFIG is never mutated by phenotype generation.
12. Experiment runs can manipulate phenotype-related initialization parameters.
13. Metrics can observe phenotype distributions.
14. Agent inspection can expose phenotype separately from state.
15. The architecture does not require reproduction/inheritance/mutation to be redesigned later.
```

---

# 45. Long-Term Architectural Invariants

These rules should remain true as Eidolon grows:

### Invariant 1 — Stable biological identity

An individual's phenotype is part of that individual's biological identity and is not silently regenerated from current global configuration.

### Invariant 2 — Explicit dependencies

Simulation systems receive the configuration/state they require rather than reading hidden global state.

### Invariant 3 — Domain ownership

Each layer owns its own calculations and state transformations.

### Invariant 4 — No high-level shortcuts

Emergent systems are produced from lower-level mechanisms rather than hardcoded outcomes.

### Invariant 5 — Determinism where intended

Controlled experiments with identical seeds and states remain reproducible.

### Invariant 6 — Inspectability

Important biological state must be observable in a renderer-independent representation.

### Invariant 7 — Checkpoint completeness

Restoring a world restores the actual biological individuals, not merely the environment around them.

### Invariant 8 — Experiment compatibility

Every meaningful biological parameter should eventually be measurable and experimentally configurable without modifying the experiment engine.

### Invariant 9 — Small interfaces

Higher-level systems consume stable, explicit interfaces rather than reaching into arbitrary internals.

### Invariant 10 — Growth without redesign

Adding reproduction, memory, psychology, social behavior, or culture should extend the architecture rather than invalidate the phenotype/state boundary.

---

# 46. Final Target Architecture

The intended long-term agent stack is:

```text
                             WORLD
                               │
                               ▼
                         ENVIRONMENT
                               │
                 ┌─────────────┴─────────────┐
                 │                           │
                 ▼                           ▼
             RESOURCES                  OTHER AGENTS
                 │                           │
                 └─────────────┬─────────────┘
                               ▼
                         PERCEPTION
                               ▲
                               │
                         PHENOTYPE
                               │
                               ▼
                         PHYSIOLOGY
                               │
                               ▼
                            NEEDS
                               │
                               ▼
                         PSYCHOLOGY
                               │
                         MEMORY ◄────────┐
                               │         │
                               ▼         │
                           DECISION      │
                               │         │
                               ▼         │
                           PLANNING      │
                               │         │
                               ▼         │
                          COMMUNICATION │
                               │         │
                               ▼         │
                        SOCIAL BEHAVIOR ─┘
                               │
                               ▼
                            CULTURE
                               │
                               ▼
                         CIVILIZATION
```

And the biological evolutionary loop is:

```text
Phenotype
   ↓
Physiology
   ↓
Behavior / survival
   ↓
Reproduction
   ↓
Inheritance
   ↓
Mutation
   ↓
New Phenotype
   ↺
```

Eidolon should therefore remain a layered causal system, not a collection of independent features attached to `Agent`.

---

# 47. Implementation Rule for Future Chats

For every significant agent subsystem, follow:

```text
requirements
    ↓
architecture
    ↓
state ownership
    ↓
data flow
    ↓
configuration impact
    ↓
RNG impact
    ↓
checkpoint impact
    ↓
experiment impact
    ↓
edge cases
    ↓
tests
    ↓
implementation
```

Do not begin implementation merely because a feature sounds straightforward.

Before changing the code, verify that the change fits this document and does not create a competing source of truth.

If a future feature appears to require violating this architecture, redesign the feature at the boundary before changing the implementation.

---

# 48. Immediate Next Step

The next coding task is **the phenotype foundation only**.

It should be designed and implemented in one coherent pass around:

```text
Phenotype
├── vision_radius
├── metabolic_rate
└── feeding_efficiency
```

with:

```text
PhenotypeConfig
PhenotypeFactory
Agent.phenotype
Physiology integration
checkpoint support
metrics
inspection compatibility
tests
```

No reproduction, inheritance, mutation, memory, or advanced psychology code should be added during that implementation.

Those systems will be built later on top of this stable foundation.

---

# 49. Final Principle

The goal is not to make agents “more complicated.”

The goal is to make the biological causal model **more coherent**.

A good Eidolon agent should eventually be understandable by tracing:

```text
what the organism is
      ↓
what state it is currently in
      ↓
what it perceives
      ↓
what drives it
      ↓
what it remembers
      ↓
what it decides
      ↓
what it does
      ↓
what happens to it
      ↓
what survives into the next generation
```

That causal chain is the foundation on which memory, psychology, social behavior, culture, and civilization should emerge.
