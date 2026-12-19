# Eidolon — Sexual Reproduction, Inheritance, and Mutation Design

## Status

**Implementation design and acceptance contract.**

This document is the source of truth for the sexual-reproduction milestone. It
turns the existing phenotype/physiology foundation into a reproducible
evolutionary loop without introducing cognition, social systems, or a second
simulation architecture.

It is grounded in the current codebase:

- `Agent` already composes immutable `AgentIdentity` and `Phenotype` with
  mutable state.
- `Phenotype` currently has vision radius, metabolic rate, and feeding
  efficiency.
- `Physiology` consumes the latter two traits; perception consumes vision.
- `Simulation` owns tick order; `FoodSystem` owns world food.
- experiments use deterministic checkpoints and effective configuration
  fingerprints.

No code is implied by this document until the implementation milestone starts.

---

## 1. Outcome

Eidolon gains a deterministic, sexual life-cycle loop:

```text
two mature compatible adults meet
        ↓
both pass health, resource, and cooldown checks
        ↓
both pay reproductive cost
        ↓
one offspring occupies a valid nearby empty tile
        ↓
each inherited trait combines both parents
        ↓
each trait may mutate within its allowed bounds
        ↓
offspring enters the next tick as a new individual
        ↓
resource pressure changes survival and later reproduction
```

The milestone is complete when the same seed, configuration, initial
checkpoint, and code version produce the same births, traits, and population
trajectory; different trait and mutation configurations can be compared through
the existing experiment framework.

---

## 2. Decisions Fixed by This Plan

### 2.1 Reproduction model

The first model is **sexual, two-parent, encounter-based reproduction**.

- A compatible pair is one female and one male adult at Chebyshev distance
  `<= 1`.
- The system does not create a mate-seeking goal, courtship, pregnancy,
  gestation, nursing, or parental care. Those require perception of agents,
  motivation, and memory, which do not exist yet.
- Contact is a local physical encounter, not hidden social knowledge. A
  reproduction system discovers only adjacent compatible pairs.
- Both parents must independently satisfy eligibility and both pay the same
  energy cost.
- A mating produces at most one offspring in this milestone.
- A failed placement produces no child, consumes no energy, and starts no
  cooldown.

This is sexual reproduction with explicit pair contribution, rather than an
asexual clone with a second agent used as decoration. It is intentionally not a
complete animal-development model.

### 2.2 Inheritance and mutation model

Inheritance and mutation ship with reproduction because an offspring must not
silently receive a regenerated global default phenotype.

- Every child receives a newly constructed immutable `Phenotype`.
- Each inherited continuous trait is the arithmetic mean of the two parent
  values before mutation.
- An inherited integer trait uses unbiased stochastic rounding of that mean:
  choose the upper integer with probability equal to the fractional component,
  otherwise choose the lower integer. This preserves the expected mean without
  a systematic rounding bias.
- Mutation is evaluated independently for every heritable trait, once per
  offspring trait.
- A mutation is a symmetric bounded perturbation. It is applied after
  inheritance and clamped to the trait's configured bounds.
- Biological sex is assigned independently at birth from the configured female
  probability. It is not inherited or mutated in this model.
- Current energy, hunger, position, age, movement history, cooldown, target,
  and alive state are never inherited.

### 2.3 Population regulation

The model has no numeric population ceiling. Population changes through
resource availability, energy expenditure, starvation deaths, reproductive
eligibility, and the requirement for an empty in-bounds birth tile. Do not
replace the removed density ceiling with a hidden limit or disease system.
Agents at zero energy face a configurable seeded starvation-death probability;
food recovery can still save them on later ticks.

### 2.4 What remains out of scope

Do not add any of the following in this milestone:

- genotype, chromosomes, alleles, dominance, recombination, or sexual
  selection;
- pregnancy, sex-specific gestation, parental investment, nests, or juvenile
  care;
- mate preference, mate search, courtship, pair bonds, kin avoidance, or
  social relationships;
- new movement traits, pathfinding, combat, water, disease, or lifespan
  modelling;
- generic event buses, save/load files, replay UI, or web UI;
- memory, goals, planning, communication, groups, culture, or civilization.

The absence of these systems is deliberate. Reproduction will expose where they
are needed later; it must not impersonate them now.

---

## 3. Invariants

The implementation must preserve all of these statements.

1. A living adult's phenotype never mutates in place.
2. An offspring's phenotype is derived only from both parent phenotypes,
   configured mutation rules, and the mutation RNG.
3. A child has its own identity, state, deque, and phenotype object. No mutable
   state object is shared with a parent or another restored branch.
4. A pair cannot produce more than one child per tick; an adult cannot belong to
   two successful matings in the same tick.
5. No two living agents occupy the same position.
6. A birth cannot place an agent outside the world.
7. Newborns do not move, eat, age, drain energy, or reproduce until the next
   simulation tick.
8. Reproduction never consumes food directly. Food remains owned by
   `FoodSystem`; parents pay energy through their biological state.
9. Agent identifiers remain unique and are never reused during a simulation,
   including after deaths and checkpoint restore.
10. A checkpoint restores reproductive state, identity, phenotype, counters,
    and every relevant RNG state exactly.
11. Changing phenotype initialization is an initialization override; changing
    reproduction and mutation rules is a runtime override when it does not
    alter the checkpoint state.
12. Metrics observe state only. They never trigger, approve, or alter a birth.

---

## 4. Data Model and Ownership

### 4.1 `Sex`

Add `src/eidolon/agents/sex.py`:

```python
class Sex(Enum):
    FEMALE = "female"
    MALE = "male"
```

`Sex` is an immutable biological characteristic. It belongs in `Phenotype`,
not in `AgentIdentity`: identity answers *which individual*, while sex answers
*what organism this individual is*. It is an enum rather than a Boolean so
inspector output, validation, and future extensions remain unambiguous.

The initial implementation supports only these two reproductive roles. Do not
claim the model represents every real-world reproductive system.

### 4.2 `Phenotype`

Extend the frozen phenotype with:

```text
sex: Sex
vision_radius: int
metabolic_rate: float
feeding_efficiency: float
```

All fields remain explicit and validated. The three existing traits are
heritable and mutable. `sex` is assigned by birth probability and is neither
averaged nor mutated.

`Phenotype.with_values()` must accept `sex` only if it remains useful for test
construction. It must never be used to change a living agent's phenotype.

### 4.3 `AgentIdentity`

Extend immutable identity with:

```text
agent_id: int
birth_tick: int
parent_ids: tuple[int, int] | ()
generation: int
```

Founders have `parent_ids=()` and `generation=0`. A child has its two parent
IDs in ascending numeric order and `generation=max(parent generations) + 1`.

Do **not** add one `lineage_id`. A single value cannot truthfully represent
sexual ancestry. Direct parent IDs plus retained agents form a lineage graph,
and `generation` is sufficient for inspection and metrics now.

### 4.4 Mutable reproductive state

Add one mutable field to `Agent`:

```text
last_reproduction_tick: int | None
```

It is current state, not biology. A parent is eligible when no successful
reproduction has occurred or `current_tick - last_reproduction_tick >=
cooldown_ticks`. Update it only after a successful birth.

The field must be included in `AgentFactory`, checkpoints, restores, inspector
output, and fixtures. Newborns start with `None`.

### 4.5 `ReproductionSystem`

Add `src/eidolon/agents/reproduction.py`. It owns pair discovery,
eligibility, deterministic matching, birth position selection, costs, and
creation requests. It does not own the simulation list, world resources,
checkpointing, or rendering.

Suggested narrow public contract:

```python
@dataclass(frozen=True, slots=True)
class ReproductionResult:
    offspring: tuple[Agent, ...]
    attempted_pairs: int
    successful_births: int
    mutation_events: int


class ReproductionSystem:
    def reproduce(
        self,
        *,
        world: World,
        agents: Sequence[Agent],
        tick: int,
        next_agent_id: int,
        config: EidolonConfig,
        reproduction_rng: Random,
        mutation_rng: Random,
    ) -> ReproductionResult:
        ...
```

`Simulation` supplies a snapshot of adults, appends returned offspring only
after every existing adult completed its normal update, advances the next ID,
and updates lifecycle counters. The reproduction system must not mutate the
`agents` list while discovering pairs.

### 4.6 `Inheritance` and `Mutation`

Add small pure modules, not a generic genetics framework:

```text
agents/inheritance.py
    combine(parent_a: Phenotype, parent_b: Phenotype, rng: Random, config)
        -> pre-mutation Phenotype values

agents/mutation.py
    mutate(inherited values, rng: Random, config)
        -> bounded Phenotype plus mutation count
```

Keeping these pure makes their formulas independently testable and avoids
putting genetic rules in either `Simulation` or `AgentFactory`.

### 4.7 Simulation-owned lifecycle bookkeeping

Add a small frozen-or-mutable `PopulationLifecycle` state model in
`core` rather than scattering counters over `Simulation`:

```text
initial_population: int
births: int
reproduction_attempts: int
successful_matings: int
mutation_events: int
```

`initial_population` is set once after initial population construction. The
other fields are incremented only from a successful reproduction pass. Deaths
remain derivable from retained agents; do not maintain a duplicate death
counter yet.

This model must be checkpointed. Do not add an unbounded in-memory event log;
the experiment design explicitly treats detailed event recording as optional
and it is not needed to calculate the required metrics.

---

## 5. Configuration

`EidolonConfig` remains the only configuration root. Add the following typed
sub-configurations in `config.py`; do not introduce a parallel biology config.

### 5.1 Trait configuration

Replace the scalar-only phenotype configuration with the following typed,
bounded definitions. These are the final configuration shapes for this
milestone:

```text
BoundedIntegerTraitConfig
    minimum: int
    maximum: int
    initial_minimum: int
    initial_maximum: int
    mutation_probability: float
    mutation_step: int

BoundedFloatTraitConfig
    minimum: float
    maximum: float
    initial_minimum: float
    initial_maximum: float
    mutation_probability: float
    mutation_magnitude: float
```

`PhenotypeConfig` contains exactly:

```text
vision_radius: BoundedIntegerTraitConfig
metabolic_rate: BoundedFloatTraitConfig
feeding_efficiency: BoundedFloatTraitConfig
female_birth_probability: float
```

Initial defaults:

```text
trait                 allowed range       initial range      mutation
vision radius         [1, 8]               [1, 4]             0.05, ±1 tile
metabolic rate        [0.50, 1.50]         [0.90, 1.10]       0.05, ±0.05
feeding efficiency    [0.50, 1.50]         [0.90, 1.10]       0.05, ±0.05
female birth chance   [0.0, 1.0]           0.50               not applicable
```

Every current access to `config.phenotype.vision_radius` must be updated to
the generated `agent.phenotype.vision_radius`; runtime systems must never read
initial-distribution configuration to obtain an individual trait. The new
experiment paths are, for example,
`phenotype.vision_radius.initial_minimum` and
`phenotype.metabolic_rate.mutation_probability`.

Do not keep a duplicated legacy scalar and nested trait definition; one value
source prevents configuration drift. Update all callers and experiment tests in
the same change.

Validation for every trait definition:

- all bounds and initial ranges are finite;
- `minimum <= initial_minimum <= initial_maximum <= maximum`;
- integer bounds and steps are actual integers, never Booleans;
- mutation probability is in `[0.0, 1.0]`;
- float mutation magnitude is finite and non-negative;
- integer mutation step is at least `1` when mutation probability is nonzero;
- female birth probability is in `[0.0, 1.0]`.

The initial sampler is uniform within the initial range, inclusive for integers
and inclusive in intent for floats. Use the dedicated phenotype RNG. Uniform
sampling is chosen over a normal distribution because it is bounded,
transparent, and needs no truncation policy.

### 5.2 Reproduction configuration

Add `ReproductionConfig` beneath `EidolonConfig`:

```text
maturity_age: int = 50
maximum_hunger: float = 25.0
minimum_energy_after_cost: float = 45.0
parent_energy_cost: float = 20.0
cooldown_ticks: int = 120
newborn_energy: float = 30.0
newborn_hunger: float = 0.0
```

Interpretation:

- Both parents must be alive, mature, and have hunger at or below
  `maximum_hunger`.
- Both must have `energy >= parent_energy_cost +
  minimum_energy_after_cost` before mating.
- Each parent loses exactly `parent_energy_cost`; therefore it retains at
  least the configured post-cost reserve.
- The child starts at age zero with `newborn_energy` and `newborn_hunger`;
  these values are validated against `NeedsConfig` limits.
- There is no configured maximum living population. Each birth still requires
  a free adjacent tile, and resource competition can reduce survival through
  energy depletion.

`NeedsConfig` includes:

```text
starvation_death_probability: float = 0.05
```

Each tick that an agent's energy is zero, the separate mortality RNG determines
whether it dies. A survivor can still move and eat during that tick, so it may
recover. Validate this probability in `[0.0, 1.0]`.

These are deliberately conservative initial values, not biological constants.
They must be calibrated through the experiments in section 11 before treating
their emergent outcome as meaningful.

Validation:

- ages, cooldown, and costs cannot be negative;
- `maximum_hunger` is within `NeedsConfig.maximum_hunger`;
- `minimum_energy_after_cost` and `newborn_energy` are within maximum energy;
- `parent_energy_cost + minimum_energy_after_cost` is within maximum energy;
- newborn hunger is within maximum hunger;
- newborn energy is no greater than twice the per-parent energy cost, so a
  birth cannot create more modeled energy than its parents spend;

### 5.3 Override classification

Update `experiments/scenario.py` classification deliberately:

- phenotype initial ranges and female birth probability are
  **initialization-sensitive**, because they alter the checkpoint population;
- reproduction maturity, health gates, cost, cooldown, newborn state,
  starvation-death probability, and trait mutation rules are
  **runtime-sensitive**;
- the effective configuration fingerprint remains required for checkpoint
  restores and results.

Mutation configuration is runtime-sensitive: it changes only offspring created
after the checkpoint, not its captured founders. A shared-checkpoint experiment
can therefore compare mutation rates honestly. Initial trait ranges and sex
probability are initialization-sensitive and must be rejected for a shared
checkpoint.

---

## 6. Deterministic Randomness

Keep random sources independent. Initial population placement, initial
phenotypes, reproduction pairing/placement, mutation, and starvation mortality
must not consume each other's random values.

```text
run seed
├── world generation RNG
├── food generation RNG
├── decoration generation RNG
├── population placement RNG
├── initial phenotype RNG
├── simulation movement RNG
├── reproduction RNG
├── mutation RNG
└── starvation mortality RNG
```

Use explicit, documented seed derivation constants in one place, alongside the
existing `seed + 1`, `seed + 2`, and `seed + 3` construction pattern. Runtime
reproduction, mutation, and mortality streams use their own documented offsets.
Do not use global `random` or derive a new stream from the current clock tick.

`Simulation` owns the runtime reproduction, mutation, and starvation mortality
`Random` instances. `Checkpoint` captures and restores their complete states
alongside the existing movement RNG state. The initial phenotype RNG belongs to initialization only;
its resulting phenotypes are captured, so its state need not be restored into a
running simulation.

---

## 7. Reproduction Algorithm

Run reproduction after all existing agents have completed physiology,
movement, and eating for the tick. The operation uses this exact procedure.

1. Build a snapshot of living agents at the end of normal agent updates.
2. Build a `Position -> Agent` index from the snapshot. Duplicate living
   positions are an invariant violation and must fail loudly in tests/debug
   paths, not be resolved by reproduction.
3. Discover adjacent, opposite-sex pairs through the eight neighboring
   positions. Canonicalize each pair by ascending ID so it appears once.
4. Filter pairs whose parents are both eligible. Count each pair that reaches
   this eligibility evaluation as a reproduction attempt.
5. Shuffle the eligible pair list with `reproduction_rng`, then iterate it.
   This removes permanent lower-ID matching priority while remaining seeded and
   reproducible.
6. Skip a pair if either parent was already reserved by an earlier successful
    mating in this tick.
7. Build the ordered set of empty in-bounds candidate positions in the union of
   both parents' Moore neighborhoods. A candidate may contain food; food is a
   resource, not occupancy. It may not contain a living agent or an offspring
   already reserved this pass.
8. If no placement exists, skip the pair with no cost or cooldown.
9. Choose one candidate using `reproduction_rng`.
10. Combine both parent phenotypes, mutate the combined values using
    `mutation_rng`, and assign newborn sex using `reproduction_rng`.
11. Deduct energy from both parents, set both `last_reproduction_tick` to the
    current tick, reserve their IDs and the birth position, then create an
    offspring through `AgentFactory` with new identity and newborn state.
12. Continue until no eligible pairs remain.
13. Return all offspring and counters. Only `Simulation` appends them after the
    pass.

The placement algorithm must construct candidate positions in a stable sorted
order before selecting randomly. Never depend on set or dictionary iteration
order for simulation outcomes.

### 7.1 Tick order

At simulation tick `t`:

```text
1. FoodSystem growth
2. Update each agent that was alive at the start of the tick
   - physiology
   - perception
   - decision
   - movement
   - eating
3. Reproduction pass over the surviving post-update adults
4. Append newborns; they have no update at tick t
5. Advance clock to t + 1
```

If a parent dies from physiology before the reproduction pass, it cannot
reproduce. A reproduction energy cost cannot kill a parent because eligibility
requires its configured post-cost reserve.

### 7.2 Pair compatibility

Compatibility in this milestone is exactly:

```text
different sex
and Chebyshev distance <= 1
and both independently eligible
and neither reserved this tick
```

Do not add kin avoidance yet. Direct parent IDs are recorded so a later social
or genetic system can add it without rewriting births.

---

## 8. Inheritance and Mutation Details

For every offspring, apply trait rules in this order.

### 8.1 Vision radius

```text
inherited = stochastic_round((parent_a.vision_radius + parent_b.vision_radius) / 2)
if mutation occurs:
    inherited += randomly chosen -mutation_step or +mutation_step
child = clamp(inherited, configured minimum, configured maximum)
```

### 8.2 Metabolic rate and feeding efficiency

For each continuous trait:

```text
inherited = (parent_a.value + parent_b.value) / 2
if mutation occurs:
    inherited += uniform(-mutation_magnitude, mutation_magnitude)
child = clamp(inherited, configured minimum, configured maximum)
```

Floating-point comparisons in tests use `pytest.approx`. Tests must check bounds
and deterministic replay, not platform-specific raw random values.

### 8.3 Mutation accounting

Count one mutation event when the configured probability selects a trait for
mutation, even if clamping leaves its final value unchanged at a bound. This
measures mutation pressure. A later metric may separately count observable
trait changes, but do not add it until an experiment needs it.

---

## 9. Checkpoint, Metrics, Inspection, and Public Contracts

### 9.1 Checkpoints

Bump checkpoint schema version to include starvation RNG state and capture/restore:

- `AgentIdentity.generation` and two parent IDs;
- `Phenotype.sex` and all heritable traits;
- `Agent.last_reproduction_tick`;
- `Simulation.next_agent_id`;
- `PopulationLifecycle` counters;
- reproduction RNG state and mutation RNG state;
- starvation mortality RNG state;
- all existing world, agent, clock, and movement RNG state.

Restore must recreate fresh objects and must never regenerate a phenotype from
the restored configuration. Old schema versions remain explicitly unsupported
unless an actual migration requirement is introduced.

### 9.2 Metrics

Add read-only default metrics:

```text
population.initial
population.births
population.reproduction_attempts
population.successful_matings
population.mutation_events
population.reproduction_rate
population.female_alive
population.male_alive
agent.average_generation
```

`population.reproduction_rate` is `successful_matings / tick` and returns zero
at tick zero. Existing trait averages and variances remain. Do not calculate a
false “fitness” metric; survival and births are observable inputs for later
analysis.

### 9.3 Inspector

Extend the existing inspector only with data already owned by the model:

```text
IDENTITY
ID, birth tick, generation, parent IDs

PHENOTYPE
sex, vision radius, metabolic rate, feeding efficiency

REPRODUCTION STATE
last successful reproduction tick, cooldown remaining
```

The renderer reads this state; no reproduction rule may depend on inspector or
selection state.

### 9.4 Existing interfaces

Update every direct `Agent`, `AgentFactory`, checkpoint, generator, test, and
inspector caller together. Do not retain an obsolete `starting_vision_radius`
or silently infer sexual state from agent ID. Search all callers before changing
the phenotype configuration shape.

---

## 10. File-Level Implementation Map

| Area | Required change | Must not do |
| --- | --- | --- |
| `agents/sex.py` | Add explicit biological sex enum. | Use a Boolean or agent-ID parity. |
| `agents/phenotype.py` | Add sex; keep immutable validation. | Mutate a parent phenotype. |
| `agents/identity.py` | Add generation; validate exactly two distinct parent IDs for children. | Add a misleading single lineage ID. |
| `agents/agent.py` | Add last successful reproduction tick. | Store genetic logic or global config writes. |
| `agents/agent_factory.py` | Construct newborn state from explicit inputs. | Decide inheritance, placement, or costs. |
| `agents/phenotype_factory.py` | Create bounded initial traits and sex from its dedicated RNG. | Reuse population placement RNG. |
| `agents/inheritance.py` | Combine trait values as pure functions. | Access simulation/world state. |
| `agents/mutation.py` | Mutate bounded inherited values as pure functions. | Mutate adult agents. |
| `agents/reproduction.py` | Match, validate, reserve, cost, and create offspring requests. | Append to simulation list or consume food. |
| `config.py` | Add typed trait ranges and `ReproductionConfig`. | Add a parallel config root. |
| `core/simulation.py` | Own timing, runtime RNGs, next ID, append, and lifecycle state. | Put inheritance equations here. |
| `experiments/checkpoint.py` | Capture complete new state and RNGs; bump schema. | Regenerate phenotype on restore. |
| `experiments/metrics.py` | Add read-only lifecycle metrics. | Mutate counters/state. |
| `experiments/scenario.py` | Classify initial versus runtime fields correctly. | Allow checkpoint-invalid shared overrides. |
| `interface/inspector.py` | Display biological/reproductive state. | Change simulation state. |
| `tests/agents/` | Cover pure construction, inheritance, mutation, and reproduction. | Depend on renderer timing. |
| `tests/simulation/` | Cover tick order and reproducibility. | Use global random state. |
| `tests/experiments/` | Cover checkpoint and override semantics. | Duplicate runner logic. |

---

## 11. Experiments and Calibration

Add experiment definitions only after unit and simulation tests pass. Use the
existing runner; do not add reproduction-specific runner paths.

### Required experiment set

1. **No-reproduction control** — set maturity above run duration through a
   valid configuration. Confirm zero births.
2. **Baseline lifecycle** — default rules across several fixed seeds. Report
   births, deaths, living population, food, trait means, and variance.
3. **Resource pressure** — compare low, normal, and high food growth using a
   shared checkpoint and identical reproduction rules.
4. **Mutation sweep** — compare mutation probability `0`, low, and moderate
   from the same checkpoint. Confirm diverging traits only after births.
5. **Initial variation sweep** — compare narrow and broad initial trait ranges
   through independent initialization, never a shared checkpoint.
6. **Starvation-mortality sweep** — compare low, baseline, and high seeded
   starvation-death probabilities and report births, deaths, food, and living
   population without imposing a population ceiling.

The first calibration goal is not a target population number. It is to detect
pathologies: instant explosion, universal extinction, never reproducing
populations, permanent sex imbalance, or a trait permanently pinned to a bound.

---

## 12. Test Plan and Acceptance Criteria

### Unit tests

- sex and all new configuration bounds reject invalid values;
- initial phenotype generation is deterministic for a fixed phenotype RNG and
  independent from population placement RNG;
- sex assignment obeys deterministic seeded sampling;
- float inheritance returns the midpoint; integer inheritance has correct
  lower/upper behavior and deterministic stochastic rounding;
- mutation can be disabled, is applied per trait, and never escapes bounds;
- mutation does not change either parent phenotype;
- starvation-death probability `0` never kills an exhausted agent, while `1`
  kills it immediately when energy reaches zero;
- eligibility rejects every independent failure: death, immaturity, hunger,
  insufficient pre-cost energy, cooldown, and incompatible sex;
- population count alone never blocks a birth when a compatible eligible pair
  and a free birth position exist;
- pair discovery emits each adjacent pair exactly once;
- a successful birth charges both parents exactly once, assigns correct parent
  IDs/generation/birth tick, and initializes independent newborn state;
- no free placement means no charge, no cooldown, and no newborn.

### Simulation tests

- newborns receive no same-tick physiology, movement, eating, or reproduction;
- one parent cannot produce two children in one tick;
- no live positions collide after multiple births;
- IDs remain unique across deaths, births, and a restored branch;
- same seed and state produce identical full signatures across many ticks,
  including identities, phenotypes, cooldowns, counters, and all RNG states;
- different mutation seed/configuration changes descendant traits but never
  invalidates bounds;
- no-reproduction configuration preserves the pre-reproduction agent trajectory
  except for explicitly added observable state.

### Checkpoint and experiment tests

- capture after births, restore two branches, and prove equal future trajectory;
- mutation/reproduction RNG states restore exactly;
- mutate one restored child/parent state and prove the other branch is isolated;
- phenotype-range overrides are rejected for shared checkpoints and work for
  independent initialization;
- reproduction/mutation runtime overrides work on a shared checkpoint and leave
  the scenario/global config unchanged;
- lifecycle metrics equal direct counts from simulation state.

### Completion gate

The milestone may be merged only when all existing tests plus the above focused
tests pass, the default deterministic simulation remains repeatable, the
inspector renders with the new data, and the baseline experiment produces a
report without failed runs.

---

## 13. Implementation Order

This is one cohesive milestone, but implementation must proceed in this order
to keep failures local and reviewable.

1. Add config models, sex, identity generation, mutable cooldown state, and
   their validation tests.
2. Refactor initial phenotype generation to use typed bounded trait settings
   and a separate phenotype RNG. Update initialization overrides and tests.
3. Add pure inheritance and mutation modules with exhaustive boundary tests.
4. Add `ReproductionSystem` with pair discovery, eligibility, reservation,
   costs, placement, and offspring construction tests.
5. Wire it into `Simulation` after existing-agent updates; add ID allocation,
   runtime RNGs, and lifecycle counters.
6. Extend checkpoint capture/restore and then add deterministic branch tests.
7. Add metrics and inspector display after the model is correct.
8. Add experiment definitions and calibrate defaults across multiple seeds.
9. Review the final diff for unchanged food authority, deterministic stream
   separation, no global configuration mutation, and absence of deferred
   cognition/social features.

Do not commit partial runtime wiring that creates agents without checkpoint,
identity, config, and test support. Intermediate local commits are fine; the
feature is not complete until the completion gate passes.

---

## 14. Known Limits and Future Hooks

This design deliberately leaves useful hooks without implementing their next
layers:

- parent IDs and generation support later lineage analysis and kin avoidance;
- typed trait bounds support later richer phenotype distributions;
- pure inheritance/mutation modules can later be replaced by genotype rules;
- the adjacent-pair matcher can later consume observations and mate preferences;
- lifecycle counters support future events without requiring an event log now;
- newborn state can later become a development/juvenile system;
- sex can later be replaced with a more nuanced reproductive model only through
  an explicit model revision and migration plan.

### 14.1 Calibration risks that must be reported, not hidden

The current three phenotype traits do not yet form a balanced ecological model.
Higher vision and feeding efficiency are direct advantages, while lower
metabolic rate lowers energy expenditure. Early evolution may therefore push
traits to their configured bounds. That outcome validates inheritance and
selection pressure; it does not establish biological realism.

Likewise, agents do not seek mates. Birth frequency depends on wandering and
food-seeking paths placing compatible adults adjacent. A zero-birth experiment
can be a valid result, but it can also reveal an encounter-rate problem rather
than an energy-rule problem. The required experiments must report both living
sex counts and adjacent eligible-pair attempts to distinguish the cases.

Do not compensate for either limitation with hidden bonuses, ID-based matching,
or automatic pair formation. Future sensory cost, mate preference, development,
and social systems need their own causal designs.

No hook authorizes speculative code. Add the next layer only when it has causal
inputs, state ownership, metrics, checkpoint representation, and tests.
