# Eidolon Configuration Design

## Purpose

`config.py` is the central human-readable tuning surface for Eidolon.

It should make it possible to change meaningful simulation assumptions without searching through the codebase for hardcoded values.

The configuration system must support two goals simultaneously:

1. **Practical tuning today** — current world-generation, population, simulation, and AI parameters should be easy to modify.
2. **Biological depth later** — the future trait, physiology, reproduction, inheritance, and mutation systems should fit into the same configuration architecture without requiring a redesign.

The configuration system should satisfy these principles:

1. **Readable** — a developer should understand a parameter without opening the implementation.
2. **Experiment-friendly** — important simulation assumptions should be easy to change.
3. **Validated** — invalid configurations should fail clearly before a simulation begins.
4. **Layered** — configuration defines rules and distributions; individuals store traits; simulation state stores temporary condition.
5. **Causal** — configuration should describe meaningful causes rather than arbitrary numbers.
6. **Deterministic** — changing presentation settings must not silently alter simulation outcomes.
7. **Stable** — future systems should extend the configuration model rather than replace it.
8. **Minimal duplication** — existing rule structures such as `FloraRule` and `DecorationRule` should remain responsible for their detailed definitions.

Configuration is not intended to contain every constant in the repository. Implementation details, rendering styling, class structure, and purely local algorithmic constants should remain in their respective modules.

---

# 1. RUN AND TIME

Parameters controlling one execution of Eidolon and the relationship between real time and simulation time.

## 1.1 Seed

Controls deterministic world generation and simulation randomness.

* Parameter: `SEED`
* Type: Integer
* Valid range: Any integer
* Default: `1078`
* Consumer:

  * world generation
  * food generation
  * decoration generation
  * initial population generation
  * runtime simulation randomness
* Experimental importance: **High**

The seed is the root of deterministic randomness.

Subsystems should derive independent random streams from the master seed so that changing one subsystem does not unnecessarily alter the random behavior of unrelated systems.

---

## 1.2 Render FPS

Controls presentation frequency only.

* Parameter: `RENDER_FPS`
* Type: Integer
* Valid range: `1+`
* Default: `60`
* Consumer: `main.py`
* Experimental importance: Low

Changing this must not change the simulation's state progression.

---

## 1.3 Base Simulation Rate

Defines how many simulation ticks occur per real-world second at `1×` playback speed.

* Parameter: `BASE_SIMULATION_TICKS_PER_SECOND`
* Type: Float
* Valid range: `> 0`
* Default: `5.0`
* Consumer: `main.py`
* Experimental importance: Medium

This parameter controls playback speed.

It does **not** define the meaning of one simulation tick.

One simulation tick remains one discrete simulation step regardless of how quickly the renderer plays it.

---

## 1.4 Simulation Speed Presets

Defines the playback multipliers exposed by the UI.

Current presets:

* `1×`
* `10×`
* `100×`

Future configuration may expose:

* `SIMULATION_SPEED_PRESETS`
* `MAX_SIMULATION_SPEED`

These are considered runtime controls rather than biological parameters.

Changing them should not change simulation logic.

---

## 1.5 Deterministic Execution

The simulation should preserve deterministic behavior whenever the same:

* seed
* configuration
* simulation code
* starting state

are used.

Rendering settings should not affect deterministic simulation results.

---

# 2. WORLD

Parameters controlling world dimensions and initial world construction.

## 2.1 World Width

* Parameter: `WORLD_WIDTH`
* Type: Integer
* Valid range: `> 0`
* Default: `30`
* Unit: tiles
* Consumer: `WorldGenerator`
* Experimental importance: **High**

---

## 2.2 World Height

* Parameter: `WORLD_HEIGHT`
* Type: Integer
* Valid range: `> 0`
* Default: `20`
* Unit: tiles
* Consumer: `WorldGenerator`
* Experimental importance: **High**

---

## 2.3 World Size Constraints

The configuration system should validate that:

* width > 0
* height > 0
* dimensions are compatible with any future world-generation algorithms
* the resulting world is large enough for any enabled population experiment

Future minimum/maximum dimension constraints may be added if performance becomes a concern.

---

## 2.4 Saved Worlds

Saved-world loading is **not yet part of the current configuration system**.

A future persistent-world system may introduce:

* world save path
* load existing world
* simulation resume
* world version

These should be added only when persistence actually exists.

There is therefore no need for a premature `REGENERATE_WORLD_ON_START` configuration parameter at the current stage.

---

# 3. TERRAIN AND ENVIRONMENT

This section controls the current simplified physical environment.

The current implementation contains:

* elevation noise
* a latitude-based temperature gradient
* elevation-based cooling
* local temperature variation
* moisture noise
* biome classification

The configuration should expose the meaningful environmental assumptions without duplicating the implementation.

---

## 3.1 Elevation Noise

Parameter group: `ELEVATION_NOISE`

Current values:

* `scale = 70.0`
* `octaves = 4`
* `persistence = 0.5`
* `lacunarity = 2.0`

Consumer: `WorldGenerator` / `NoiseGenerator`

Experimental importance: **High**

### Meaning

Controls the spatial structure and roughness of the elevation field.

---

## 3.2 Temperature Noise

Parameter group: `TEMPERATURE_NOISE`

Current values:

* `scale = 150.0`
* `octaves = 3`
* `persistence = 0.5`
* `lacunarity = 2.0`

Consumer: `WorldGenerator`

Experimental importance: Medium

### Meaning

Controls local temperature variation layered over the large-scale latitude gradient.

---

## 3.3 Temperature Model

The current simplified model uses:

* latitude
* elevation
* local noise variation

Current parameters:

* `ELEVATION_COOLING_FACTOR = 0.20`
* `TEMPERATURE_VARIATION_AMPLITUDE = 0.20`

Consumer: `WorldGenerator`

Experimental importance: **High**

### Important constraint

These parameters should remain dimensionless normalized model coefficients until a more physical climate model is introduced.

---

## 3.4 Moisture Noise

Parameter group: `MOISTURE_NOISE`

Current values:

* `scale = 120.0`
* `octaves = 3`
* `persistence = 0.5`
* `lacunarity = 2.0`

Consumer: `WorldGenerator`

Experimental importance: **High**

---

## 3.5 Future Climate Model

Reserved for later environmental development.

Potential future parameters:

* rainfall
* evaporation
* wind
* water-cycle rate
* river generation
* lake generation
* soil moisture
* seasonal rainfall
* seasonal temperature
* water-body moderation
* atmospheric transport

These should enter configuration only when the corresponding simulation systems exist.

---

# 4. VEGETATION AND RESOURCES

Vegetation configuration has two levels:

### Global system configuration

Belongs in `config.py`.

### Per-flora ecological definitions

Remain in `generation/flora_rules.py`.

This boundary should be preserved.

---

## 4.1 Global Vegetation Density

* Parameter: `GLOBAL_VEGETATION_DENSITY_MULTIPLIER`
* Type: Float
* Valid range: `>= 0`
* Default: `1.0`
* Consumer: vegetation generation
* Experimental importance: **High**

Controls overall vegetation abundance without rewriting individual flora definitions.

---

## 4.2 Global Food Growth

* Parameter: `GLOBAL_FOOD_GROWTH_MULTIPLIER`
* Type: Float
* Valid range: `>= 0`
* Default: `1.0`
* Consumer: `FoodSystem`
* Experimental importance: **High**

Conceptually:

```text
effective_growth_rate
=
flora_rule_growth_rate
×
global_growth_multiplier
```

---

## 4.3 Global Initial Food

* Parameter: `GLOBAL_INITIAL_FOOD_MULTIPLIER`
* Type: Float
* Valid range: `>= 0`
* Default: `1.0`
* Consumer: initial food generation
* Experimental importance: High

This modifies initial resource abundance without changing the ecological identity of individual flora.

---

## 4.4 Flora Rules

Detailed flora definitions remain in:

`generation/flora_rules.py`

These define:

* flora type
* weight
* density
* temperature suitability
* moisture suitability
* food capacity
* growth rate
* initial fill range

`config.py` should not duplicate these definitions.

This preserves the existing rule-based architecture.

---

## 4.5 Decoration Rules

Detailed decoration definitions remain in:

`generation/decoration_rules.py`

A future:

`GLOBAL_DECORATION_DENSITY_MULTIPLIER`

may be added if global decoration experiments become useful.

---

# 5. POPULATION AND AGENT INITIALIZATION

This section controls how individuals enter the initial simulation.

It does not define their complete biology.

---

## 5.1 Initial Population Mode

The initial system currently uses stochastic per-tile spawning.

Current mode:

`SPAWN_PROBABILITY`

Future modes may include:

* `SPAWN_PROBABILITY`
* `FIXED_COUNT`
* `DENSITY_TARGET`

The configuration architecture should allow additional initialization strategies later without changing the `Agent` model.

---

## 5.2 Initial Spawn Probability

* Parameter: `INITIAL_AGENT_SPAWN_PROBABILITY`
* Type: Float
* Valid range: `0.0–1.0`
* Default: `0.05`
* Consumer: `AgentGenerator`
* Experimental importance: **High**

This remains the current population-density control.

---

## 5.3 Initial Population Limit

Optional future population constraint.

* Parameter: `INITIAL_POPULATION_LIMIT`
* Type: Integer | None
* Default: `None`
* Consumer: population generation
* Experimental importance: Medium

When enabled, generation should stop once the requested population has been created.

---

## 5.4 Initial Placement Rules

Current placement constraints include:

* one agent per tile
* no initial spawning on food-producing tiles

Future configuration may expose additional placement rules.

These should remain population-generation rules rather than agent biology.

---

## 5.5 Initial Biological State

Current prototype parameters:

* `STARTING_ENERGY`
* `STARTING_HUNGER`
* `STARTING_AGE`

These should be treated as **initialization defaults**, not permanent descriptions of the Agent model.

Once biological initialization exists, starting state may become dependent on:

* age
* developmental stage
* phenotype
* developmental randomness

---

# 6. AGENT MODEL: TRAITS, STATE, AND LIFE HISTORY

This section establishes the conceptual model that all later biological systems must follow.

An individual agent should eventually contain three fundamentally different categories of information:

```text
Agent
├── Traits
├── Current State
└── Life History
```

These categories must not be collapsed into one structure conceptually, even if they are initially stored close together in code.

---

## 6.1 Traits

Traits are relatively stable properties of an individual.

Examples:

* metabolic rate
* body size
* sensory capability
* movement efficiency
* fertility tendency

Traits may be inherited and mutated.

---

## 6.2 Current State

State describes what is happening to the individual now.

Examples:

* energy
* hunger
* current position
* current target
* current action
* health
* temporary physiological condition

State should generally not be inherited directly.

---

## 6.3 Life History

Life history describes persistent events and milestones from an individual's lifetime.

Potential fields:

* age
* maturity state
* births
* offspring count
* reproduction history
* major injuries
* developmental milestones

Life history is not equivalent to either a trait or a momentary state.

---

# 7. NEEDS AND PHYSIOLOGY

This section defines how an agent's biological state changes.

The current prototype uses fixed values such as:

* hunger increase per tick
* energy decrease per tick
* fixed food request

These are temporary abstractions.

The eventual physiology system should derive these effects from the individual's phenotype.

---

## 7.1 Energy

Current state:

* starting energy
* current energy

Future physiology parameters:

* maximum energy storage
* minimum viable energy
* basal energy expenditure
* activity expenditure
* food-derived energy
* starvation penalty

---

## 7.2 Hunger

Hunger should eventually have a clearly defined semantic meaning.

Possible interpretation:

> Hunger represents the individual's accumulated physiological demand for food.

Future parameters:

* hunger accumulation
* hunger threshold
* hunger reduction from food
* critical hunger level

Hunger should not simply be an arbitrary timer independent of energy.

---

## 7.3 Metabolism

A future metabolic trait should influence:

* basal energy consumption
* potentially activity cost
* potentially food requirement

This is an important example of a trait becoming causally useful.

---

## 7.4 Movement Cost

Movement should eventually have a biological energy cost.

Potential influences:

* body size
* movement efficiency
* terrain, if terrain eventually becomes traversable in a meaningful physical sense

Movement cost should not become an arbitrary global constant if it is intended to represent biology.

---

## 7.5 Food Conversion

Consumed food should eventually influence:

* hunger
* energy

through explicit physiological rules.

A future parameter or trait may describe food conversion efficiency.

---

## 7.6 Death

Death should be a consequence of biological condition.

Potential causes:

* critical energy depletion
* prolonged starvation
* excessive age
* severe physiological damage
* future environmental hazards

Death should not become a collection of unrelated magic thresholds.

---

# 8. AI AND BEHAVIOR

The AI layer should consume biological state and traits but remain responsible for decisions.

The relationship should be:

```text
Traits
    ↓
Physiology / perception
    ↓
Current state
    ↓
AI decision
    ↓
Action
```

The AI should not directly modify biological traits.

---

## 8.1 Food Utility

Current parameters:

* `FOOD_WEIGHT = 1.0`
* `TRAVEL_COST_WEIGHT = 0.5`

These should move into configuration.

Their interpretation should remain:

* food desirability
* travel penalty

---

## 8.2 Perception

Current perception uses:

`vision_radius`

Eventually, effective perception should be derived from the individual's sensory phenotype.

Potential inputs:

* sensory range
* sensory quality
* sensory cost
* environmental visibility

A single universal `vision_radius` should therefore eventually disappear as the biological system matures.

---

## 8.3 Movement

Current movement consists of:

* movement toward food
* wandering
* recent-position avoidance
* collision/occupancy checks

The movement algorithm itself should remain in the AI/simulation code.

Configurable behavioral parameters may eventually include:

* exploration tendency
* food-seeking threshold
* movement cost weighting
* avoidance strength

---

# 9. TRAITS AND PHENOTYPE

This is the foundation for future reproduction.

The configuration must describe **how individual traits are generated**, not directly assign a universal value to every agent.

---

## 9.1 Trait Design Requirements

Every trait must satisfy the following:

1. It has a measurable consequence in the simulation.
2. It can plausibly vary between individuals.
3. It has explicit bounds.
4. Its meaning is clearly defined.
5. Its relationship with other traits is understood.
6. It can be tested independently.
7. It has a reason to be heritable.

A trait should never exist simply because it makes the Agent class look more sophisticated.

---

## 9.2 Trait Categories

The initial biological model should provide room for the following categories.

### Morphology

Potential traits:

* body size
* body mass
* movement efficiency
* energy storage capacity

### Metabolism

Potential traits:

* basal metabolic rate
* activity cost multiplier
* food conversion efficiency

### Perception

Potential traits:

* sensory range
* detection quality
* sensory energy cost

### Development

Potential traits:

* maturation timing
* development rate
* aging rate
* lifespan tendency

### Reproduction

Potential traits:

* reproductive tendency
* reproductive efficiency
* recovery time
* offspring investment

These are **candidate categories**, not yet final trait fields.

---

## 9.3 Trait Schema

Each trait should eventually have a formal definition containing conceptually:

```text
Trait
├── identifier
├── meaning
├── minimum
├── maximum
├── central tendency
├── initial variation
├── distribution type
├── mutation behavior
├── inheritance behavior
└── simulation effects
```

This is more important than the numerical values.

---

## 9.4 Trait Distributions

Initial populations should contain natural variation without manually assigning traits.

Supported future distribution types may include:

* uniform
* normal
* bounded normal
* custom bounded distributions

The distribution must respect explicit trait bounds.

---

## 9.5 Trait Bounds

Every trait must have:

* minimum possible value
* maximum possible value

Example only:

```text
metabolic_rate ∈ [0.8, 1.2]
```

The actual biological ranges will be designed separately during the Agent Biology milestone.

---

## 9.6 Trait Relationships

Traits should not automatically be treated as statistically independent.

Potential relationships:

```text
body size
    ↘
     energy storage
    ↘
     movement cost

metabolic rate
    ↘
     energy consumption

sensory capability
    ↘
     detection quality
    ↘
     sensory cost
```

Future configuration should allow these causal relationships to be expressed explicitly.

---

## 9.7 Trait Effects

A trait should ideally have one or more downstream consumers.

Examples:

```text
metabolic_rate
    → basal energy expenditure

movement_efficiency
    → movement cost

sensory_range
    → perception radius

food_efficiency
    → energy gained from food

maturity_tendency
    → reproductive eligibility
```

This makes traits causally meaningful.

---

# 10. DEVELOPMENT AND AGING

This deserves its own layer instead of being buried inside reproduction.

Future developmental systems may include:

* juvenile stage
* maturation
* adult stage
* aging
* senescence

Potential configuration parameters:

* maturity age/distribution
* development rate
* aging rate
* lifespan distribution
* age-dependent physiological changes

Development should eventually allow the same phenotype to behave differently at different life stages.

---

# 11. REPRODUCTION

Reproduction should create genuinely new individuals rather than copying a parent.

The reproduction system should consume:

* biological state
* traits
* life history
* local/resource conditions

and produce:

* a new individual
* inherited traits
* new developmental state

---

## 11.1 Reproductive Eligibility

Potential requirements:

* biological maturity
* sufficient physiological condition
* sufficient energy/resources
* reproduction cooldown complete
* future partner compatibility

Eligibility should emerge from state and traits rather than a single universal age check.

---

## 11.2 Reproduction Cost

Reproduction should consume biological resources.

Potential costs:

* energy
* food
* time/recovery
* future parental investment

The cost should use the same physiology model as other energy expenditure.

---

## 11.3 Offspring Count

Future configuration:

* minimum offspring
* maximum offspring
* offspring distribution

The initial implementation should remain conservative so population growth does not immediately overwhelm the environment.

---

## 11.4 Population Feedback

Reproduction should naturally interact with resource pressure.

Desired long-term loop:

```text
resources
   ↓
survival
   ↓
reproductive condition
   ↓
births
   ↓
population
   ↓
resource pressure
   ↓
survival
```

This feedback loop is more important than creating a complicated mating feature.

---

# 12. INHERITANCE

Inheritance operates on traits.

Temporary state must not simply be copied from parents.

---

## 12.1 Parent Contribution

The initial model should likely combine both parents.

Conceptually:

```text
Parent A trait
        +
Parent B trait
        ↓
Inherited child trait
```

The exact inheritance equation remains a design decision for the Agent Biology milestone.

---

## 12.2 Inheritance Variance

Inheritance may contain variation separate from explicit mutation.

This distinction must remain clear:

```text
Inheritance
    = how parental information combines

Mutation
    = additional stochastic change
```

---

## 12.3 Trait-by-Trait Inheritance

Traits should eventually be inherited independently unless a biological relationship specifically connects them.

This makes the model extensible.

---

## 12.4 Non-Inherited State

The following must not be directly inherited:

* current energy
* current hunger
* current position
* recent movement
* current target
* current decision
* temporary injuries unless explicitly modeled as inherited biology

A child starts with a new state generated from the developmental system.

---

# 13. MUTATION

Mutation provides controlled divergence from inherited phenotype.

---

## 13.1 Mutation Probability

* Parameter: `MUTATION_PROBABILITY`
* Type: Float
* Valid range: `0.0–1.0`

This controls the probability that an individual trait mutates during reproduction.

The exact interpretation should be explicitly defined as either:

* probability per offspring trait
* probability per reproduction event
* probability per locus/trait component

The first implementation should choose one and document it clearly.

---

## 13.2 Mutation Magnitude

* Parameter: `MUTATION_STRENGTH`
* Type: Float
* Valid range: `>= 0`

Defines the magnitude of mutation relative to the inherited trait.

Mutation should normally be small relative to the trait's permitted range.

---

## 13.3 Mutation Distribution

Potential approaches:

* symmetric bounded perturbation
* bounded Gaussian perturbation
* trait-specific mutation distributions

The default should be centered around zero so mutation does not systematically bias evolution in one direction.

---

## 13.4 Mutation Bounds

Mutation must always respect trait bounds.

Conceptually:

```text
inherited value
      ↓
mutation
      ↓
validate / clamp
      ↓
child trait
```

No mutation should create an impossible phenotype.

---

## 13.5 Trait-Specific Mutation

Eventually, each trait should be able to define:

* mutation probability
* mutation magnitude
* mutation distribution

This is preferable to one universal mutation behavior.

A global mutation parameter may still act as a multiplier.

---

# 14. EXPERIMENTS AND OBSERVABILITY

The configuration system should make Eidolon useful as an experimental simulation platform.

Experiments should be reproducible and measurable.

---

## 14.1 Population Experiments

Examples:

* low initial population
* normal population
* high initial population

Observe:

* population trajectory
* resource pressure
* births
* deaths
* average age

---

## 14.2 Resource Experiments

Examples:

* low food growth
* normal food growth
* high food growth

Observe:

* survival
* hunger
* food depletion
* population stability
* reproductive activity

---

## 14.3 Trait Variation Experiments

Examples:

* zero variation
* narrow variation
* normal variation
* high variation

Observe:

* trait distributions
* survival differences
* population composition

---

## 14.4 Mutation Experiments

Examples:

* mutation disabled
* low mutation
* moderate mutation
* high mutation

Observe:

* phenotype distribution over time
* trait divergence
* survival differences
* population adaptation

---

## 14.5 Deterministic Experiments

A reproducible run should conceptually be identified by:

```text
SEED
+
CONFIGURATION
+
SIMULATION CODE VERSION
=
REPRODUCIBLE RUN
```

Future observability tooling should eventually record the active configuration alongside simulation results.

---

# 15. VALIDATION AND CONFIGURATION INTEGRITY

Configuration should validate itself before the simulation begins.

Validation should cover:

### Basic constraints

* positive dimensions
* valid probabilities
* positive rates
* non-negative costs
* valid noise parameters
* valid trait ranges

### Cross-parameter constraints

Examples:

```text
minimum trait <= maximum trait

minimum offspring <= maximum offspring

mutation probability ∈ [0, 1]

temperature variation >= 0

simulation rate > 0
```

### Biological consistency

Future checks should include:

* maturity age compatible with lifespan
* reproduction cooldown compatible with reproductive lifetime
* trait distributions inside trait bounds
* mutation strength compatible with trait range

Invalid configurations should produce a clear startup error.

---

# 16. CONFIGURATION BOUNDARIES

The following rules define what belongs in `config.py`.

## Put it in configuration when:

* changing it represents a meaningful experiment
* it controls a world or simulation assumption
* it controls a population-level distribution
* it controls biological rules
* it is expected to be tuned repeatedly
* it has an identifiable interpretation

## Keep it outside configuration when:

* it is purely an implementation detail
* it defines class structure
* it is purely rendering presentation
* it is internal to one small algorithm
* exposing it would make the system harder to understand
* it duplicates an already well-encapsulated rule object

Examples of things that should remain outside `config.py`:

* Pygame colors
* UI spacing
* font sizes
* dataclass structure
* rendering primitives
* internal collection choices

---

# 17. FUTURE CONFIGURATION AREAS

These remain intentionally reserved.

## Climate

* seasons
* rainfall
* evaporation
* wind
* water cycle

## Fauna

* species
* predator/prey relationships
* population dynamics
* food webs

## Development

* growth stages
* juvenile/adult stages
* aging
* senescence

## Communication

* communication range
* signal reliability
* communication cost

## Social Systems

* group formation
* cooperation thresholds
* social memory
* affiliation

## Settlements

* settlement formation thresholds
* carrying capacity
* resource clustering

## Economy

* production
* exchange
* trade
* scarcity

## Culture

* cultural transmission
* adoption
* persistence
* mutation of cultural information

These should only enter configuration when their underlying simulation systems become real.

---

# 18. CONFIGURATION ARCHITECTURE

The intended conceptual flow is:

```text
                     config.py
                         │
       ┌─────────────────┼──────────────────┐
       │                 │                  │
       ▼                 ▼                  ▼
     WORLD          POPULATION          BIOLOGY
       │                 │                  │
       ▼                 ▼                  ▼
world generation   trait generation    physiology
                                             │
                                             ▼
                                       development
                                             │
                                             ▼
                                        reproduction
                                             │
                                             ▼
                                        inheritance
                                             │
                                             ▼
                                          mutation
```

The critical distinction is:

```text
CONFIGURATION
    ↓
defines rules, ranges, and distributions

INDIVIDUAL TRAITS
    ↓
defines one individual's relatively stable phenotype

INDIVIDUAL STATE
    ↓
defines what is happening to that individual now

LIFE HISTORY
    ↓
defines what has happened to that individual over time
```

---

# 19. IMPLEMENTATION DIRECTION

The eventual configuration implementation should preferably expose logically grouped configuration rather than one unstructured list of constants.

Conceptually:

```text
Config
├── run
├── world
├── terrain
├── vegetation
├── population
├── needs
├── ai
├── traits
├── development
├── reproduction
├── inheritance
├── mutation
└── experiments
```

The exact Python representation can be decided during implementation.

The configuration interface should remain:

* easy to read
* easy to autocomplete
* easy to validate
* easy to test
* easy to extend

---

# 20. FINAL DESIGN GOAL

The configuration system should eventually allow questions such as:

* What happens if food regenerates twice as quickly?
* What happens if the initial population is ten times larger?
* What happens when metabolic variation increases?
* What happens when movement becomes energetically expensive?
* What happens when reproduction becomes more costly?
* What happens when sensory capability varies strongly between individuals?
* What happens when mutation is disabled?
* What happens when mutation increases?
* Does environmental scarcity select for different phenotypes?
* Do certain phenotypes become more common over generations?
* Does population diversity increase or decrease over time?

These experiments should be possible without rewriting the underlying simulation architecture.

The goal is therefore not:

> "Put constants in `config.py`."

The goal is:

> **Make Eidolon experimentally tunable while preserving a clean causal separation between world rules, population distributions, individual traits, temporary biological state, and life history.**
