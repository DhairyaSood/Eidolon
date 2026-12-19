# Eidolon Experiment Framework Design

## 1. Purpose

The Experiment Framework is the infrastructure used to run, observe, compare, and analyze Eidolon simulations under controlled conditions.

Its immediate purpose is to support:

- comparing two or more simulation conditions,
- measuring how configuration changes affect outcomes,
- reproducing simulation runs,
- recording simulation trajectories,
- comparing multiple runs,
- and eventually performing parameter sweeps and replicated experiments.

Its long-term purpose is to make Eidolon usable as an experimental simulation platform rather than merely a program that displays a world.

The framework must remain independent from the simulation itself.

The simulation should not know that experiments exist.

---

# 2. Core Philosophy

Eidolon is intended to be a systems-first world simulator.

The experiment framework therefore exists to answer questions such as:

> What changed?

and eventually:

> Why did it change?

The framework should support observation of emergent behavior without introducing simulation-specific behavior into the experiment infrastructure.

The system must preserve these architectural principles:

1. Simulation logic remains inside simulation systems.
2. Experiment logic remains outside the simulation.
3. Rendering is not part of experimental correctness.
4. Experiments should be reproducible whenever deterministic simulation permits it.
5. Experiments should support both controlled comparisons and independent replication.
6. Two-run comparison is only the first use case; the underlying model must support any number of runs.
7. Metrics, events, checkpoints, comparison, analysis, and reporting are different concepts and must remain separate.
8. The framework should remain usable as Eidolon grows from a simple world simulation into a complex multi-agent world.
9. `EidolonConfig` remains the single configuration model for Eidolon.
10. The global `CONFIG` object represents the normal application's configuration and must never be mutated by an experiment.
11. Experiments operate on isolated `EidolonConfig` instances.
12. Simulation and generation systems must receive experiment-specific configuration explicitly rather than secretly reading the global `CONFIG`.

---

# 3. Core Concepts

The experiment framework is built around four primary concepts:

```text
Scenario
    ↓
Experiment
    ↓
Run
    ↓
Result
```

Their meanings are intentionally distinct.

## 3.1 Scenario

A `Scenario` describes the universe in which an experiment takes place.

It defines the common starting conditions, including:

- an `EidolonConfig` instance,
- world-generation parameters through that configuration,
- population-generation parameters through that configuration,
- seed policy,
- initialization policy,
- and scenario metadata.

A scenario answers:

> What world are we studying?

A scenario is not itself a simulation run.

A scenario must never depend on or mutate the process-global `CONFIG`.

## 3.2 Experiment

An `ExperimentSpec` describes what is being tested.

It defines:

- experiment identity,
- scenario,
- one or more run specifications,
- runtime duration,
- sampling policy,
- requested metrics,
- optional event collection,
- and experimental intent.

An experiment answers:

> What question are we testing?

## 3.3 Run

A run represents one execution under one experimental condition.

A run has:

- a unique identifier,
- a label,
- effective configuration,
- initialization overrides where applicable,
- runtime overrides where applicable,
- seed policy,
- initial state,
- simulation trajectory,
- sampled metrics,
- optional events,
- and a final result.

An experiment must conceptually contain a list of runs rather than specifically a baseline and one variant.

Two runs are simply the smallest useful experiment.

## 3.4 Result

A `RunResult` is the recorded outcome of one run.

It should contain enough information to understand and reproduce what happened without reaching back into the live simulation object.

A result should include:

- run identity,
- experiment identity,
- scenario identity,
- effective configuration or a stable configuration representation,
- seed information,
- initialization metadata,
- initial-state metadata,
- final-state metadata,
- metric time series,
- final metrics,
- event information when enabled,
- execution status,
- and failure information if applicable.

---

# 4. Configuration Architecture

The experiment framework does not introduce a second configuration system.

The existing `EidolonConfig` remains the canonical configuration model.

The intended structure is:

```text
config.py
    │
    ├── EidolonConfig
    │       ├── run
    │       ├── world
    │       ├── terrain
    │       ├── biome
    │       ├── vegetation
    │       ├── population
    │       ├── needs
    │       └── ai
    │
    └── CONFIG
         = normal application configuration instance
```

The experiment system uses the same `EidolonConfig` type.

It does not create parallel `ExperimentConfig`, `ScenarioConfig`, or `VariantConfig` hierarchies.

## 4.1 Global `CONFIG`

The global `CONFIG` represents the normal application's configuration. The normal application can continue using it for normal world generation, agent generation, and simulation.

Experiments must not mutate it.

## 4.2 Scenario Configuration

A scenario contains its own isolated `EidolonConfig` instance:

```text
Global CONFIG
      ↓
isolated configuration copy
      ↓
Scenario.config
```

The scenario configuration represents the base configuration for the experiment.

## 4.3 Run Configuration

Each run derives its effective configuration from the scenario configuration:

```text
Scenario.config
      ↓
copy
      ↓
Run initialization overrides
      ↓
Run runtime overrides
      ↓
Effective EidolonConfig
```

The resulting configuration belongs to the run.

## 4.4 Configuration Isolation

A run must never mutate global `CONFIG`, another run's configuration, the scenario's base configuration, or another run's effective configuration.

This guarantees independent runs, deterministic experiments, test isolation, future parallel execution, nested experiments, and reproducibility.

## 4.5 Configuration Resolution

Before a run begins, the framework must:

1. obtain the scenario configuration,
2. create an isolated configuration instance,
3. apply allowed initialization overrides,
4. apply allowed runtime overrides,
5. validate the resulting configuration,
6. freeze the resolved configuration conceptually for the duration of the run.

The runner executes only against the resolved configuration.

## 4.6 Explicit Configuration Dependencies

Current Eidolon systems may directly read the global `CONFIG`.

For the experiment architecture to work correctly, experiment-sensitive systems must instead receive an explicit `EidolonConfig` dependency.

The intended direction is:

```text
Before:
System → global CONFIG

After:
System → explicit EidolonConfig
```

Examples include `Simulation`, `FoodSystem`, `AgentGenerator`, `FoodGenerator`, `BiomeClassifier`, vegetation calculations, AI decision functions, and future configuration-sensitive systems.

This is a supporting architectural refactor required by the experiment framework. It does not create a new configuration system.

## 4.7 Normal Application Compatibility

The normal application must continue to work without experiment infrastructure:

```text
python -m eidolon.main

CONFIG
   ↓
EidolonConfig
   ↓
Simulation(config=CONFIG)
```

The experiment framework is not involved.

---

# 5. High-Level Architecture

```text
                         ExperimentSpec
                              │
                              ▼
                           Scenario
                              │
                    Base EidolonConfig
                              │
                 ┌────────────┴────────────┐
                 │                         │
                 ▼                         ▼
       Shared Initial State        Independent Initialization
                 │                         │
           Checkpoint(s)                   │
                 │                         │
          ┌──────┼──────┐             ┌────┴────┐
          ▼      ▼      ▼             ▼         ▼
        Run A   Run B   Run C        Run D     Run E
          │      │      │             │         │
          └──────┼──────┘             └────┬────┘
                 │                         │
                 └────────────┬────────────┘
                              ▼
                            Runner
                              │
                              ▼
                         RunResult[]
                              │
                    ┌─────────┼─────────┐
                    ▼         ▼         ▼
                 Metrics    Events   Metadata
                    │         │         │
                    └─────────┼─────────┘
                              ▼
                         Comparison
                              │
                              ▼
                           Analysis
                              │
                              ▼
                          Reporting
```

The important boundary is:

```text
Simulation
    ← does not depend on →
Experiments
```

The experiment framework creates and controls simulation instances from outside.

---

# 6. Package Structure

The experiment framework should live in:

```text
src/eidolon/experiments/
```

The package should contain:

```text
experiments/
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

`__init__.py` is only the package interface. The remaining nine modules have distinct responsibilities.

---

# 7. `spec.py`

## Responsibility

Define what an experiment is.

This module contains declarative experiment specifications.

It must not create worlds, run simulations, calculate metrics, compare results, mutate global configuration, or print reports.

## 7.1 `ExperimentSpec`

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

## 7.2 `RunSpec`

A `RunSpec` defines one experimental condition:

```text
RunSpec
├── identifier
├── label
├── initialization overrides
├── runtime overrides
├── seed policy
└── optional metadata
```

A run should normally specify only what differs from the scenario.

## 7.3 Initialization Overrides

Initialization overrides describe changes that intentionally affect the initial state.

Examples:

```text
world width
world height
terrain noise
biome thresholds
vegetation density
initial food
initial population
starting agent state
generation seed
```

When initialization overrides are present, the affected run normally requires independent initialization.

## 7.4 Runtime Overrides

Runtime overrides describe behavior that can differ after a shared initial state has been created.

Examples:

```text
food growth
energy drain
AI weights
future reproduction rules
future mutation rules
future runtime climate behavior
```

A run using only runtime overrides may use a shared checkpoint.

## 7.5 N-Run Design

The specification must support 2, 3, 10, 100, or more runs without changing its representation. A two-run experiment is not a special case.

---

# 8. `scenario.py`

## Responsibility

Define the common universe in which runs are created.

It should own the concept of an initial simulation setup but should not own ongoing simulation behavior.

## 8.1 Scenario Components

A scenario may contain:

- base `EidolonConfig`,
- scenario identifier,
- seed policy,
- initialization policy,
- and future scenario metadata.

World and population generation parameters are represented through the scenario's `EidolonConfig`.

The scenario should not duplicate configuration fields that already exist in `EidolonConfig`.

## 8.2 Scenario Configuration Ownership

The scenario owns an isolated configuration instance:

```text
Global CONFIG
      ↓
isolated copy
      ↓
Scenario.config
```

Changing the scenario configuration must not alter global `CONFIG`.

## 8.3 Scenario vs Run

A scenario describes:

> the common universe.

A run describes:

> one experimental condition inside that universe.

The scenario must not contain temporary run-specific overrides.

---

# 9. Initialization and Runtime Parameters

The framework must distinguish between two conceptual categories.

## 9.1 Initialization-Affecting Parameters

Examples:

- world width,
- world height,
- terrain noise,
- biome thresholds,
- vegetation density,
- initial food,
- initial population,
- starting agent configuration,
- generation seed.

Changing these can change the initial state.

## 9.2 Runtime-Affecting Parameters

Examples:

- food growth,
- energy drain,
- AI weights,
- future reproduction rules,
- future mutation parameters,
- future climate runtime behavior.

Changing these can potentially leave the initial state unchanged while changing the trajectory.

## 9.3 Why This Distinction Exists

The framework needs to know whether two runs can legitimately branch from the same checkpoint.

For example:

```text
same initial state
+
food growth = 1.0
vs
food growth = 2.0
```

is a valid controlled runtime comparison.

But:

```text
world width = 30
vs
world width = 50
```

cannot use the same initial checkpoint.

This distinction must therefore be explicit.

---

# 10. Experimental Initialization Modes

The framework must support at least two initialization modes.

## 10.1 Shared Checkpoint

Used when runs should begin from exactly the same simulation state.

```text
Initial State
     │
 ┌───┴───┐
 ▼       ▼
Run A   Run B
```

This is the preferred mode for controlled causal comparisons.

The two simulations receive independent runtime objects but begin from equivalent checkpoint state.

## 10.2 Independent Initialization

Used when initial conditions intentionally differ.

Examples:

- different seeds,
- different world dimensions,
- different biome thresholds,
- different initial populations,
- different world-generation parameters.

Each run creates its own initial state.

This mode is essential for independent replication, robustness analysis, initialization experiments, and experiments where the starting world is itself the variable.

## 10.3 Explicit Intent

The framework should not silently guess whether a change is safe for shared-state branching.

Experimental intent must be explicit:

```text
SHARED_CHECKPOINT
```

means the runs must begin from the same exact checkpoint.

```text
INDEPENDENT_INITIALIZATION
```

means the runs intentionally generate their own initial states.

If a requested configuration is incompatible with the selected mode, the experiment should fail clearly before execution.

---

# 11. Configuration Compatibility Validation

Before a run begins, the framework must validate that its configuration overrides are compatible with the chosen initialization strategy.

Examples:

```text
SHARED_CHECKPOINT
+
world.width override
→ invalid
```

```text
SHARED_CHECKPOINT
+
food_growth runtime override
→ valid
```

The framework should fail early rather than silently produce an invalid comparison.

---

# 12. `runner.py`

## Responsibility

Execute runs.

The runner should be as generic as possible.

It must not contain experiment-specific conditionals such as:

```text
if food experiment...
if mutation experiment...
if population experiment...
```

The runner simply executes whatever configuration and state it receives.

## 12.1 Run Lifecycle

```text
CREATED
   ↓
CONFIGURED
   ↓
INITIALIZED
   ↓
RUNNING
   ↓
COMPLETED
```

Possible exceptional states:

```text
FAILED
CANCELLED
```

`CONFIGURED` represents successful resolution and validation of the effective configuration.

## 12.2 Runner Responsibilities

The runner should:

1. resolve the effective configuration,
2. validate the effective configuration,
3. obtain or create the initial state,
4. create the simulation with the resolved configuration,
5. execute simulation ticks,
6. sample configured metrics,
7. collect optional events,
8. finalize the run,
9. produce a `RunResult`.

## 12.3 Runner Must Not

The runner must not:

- know how food works,
- know how agents decide,
- know how reproduction works,
- know how metrics are calculated internally,
- compare runs,
- mutate global `CONFIG`,
- generate terminal reports.

Those responsibilities belong elsewhere.

---

# 13. `checkpoint.py`

## Responsibility

Represent a restorable simulation state.

A checkpoint is not a copy of a `Simulation` object. It is a deliberate representation of the state needed to reproduce or branch a simulation.

## 13.1 Current Checkpoint Content

For the current Eidolon architecture, this may include:

```text
World state
Agents
Simulation clock
Runtime system state
Simulation RNG state
Relevant subsystem RNG state
```

The checkpoint representation must capture everything required to continue the simulation deterministically from that point.

## 13.2 Future Checkpoint Content

As Eidolon grows, checkpoint state may include:

```text
Terrain
Climate
Water systems
Soil
Flora
Fauna
Agents
Agent traits
Agent memory
Agent relationships
Settlements
Culture
Event queues
System states
RNG states
```

The checkpoint abstraction must allow this expansion without forcing the experiment architecture to change.

## 13.3 RNG State

Randomness is part of simulation state.

A checkpoint must eventually capture the relevant random-state information required to continue deterministically from the checkpoint.

Because Eidolon uses independent random streams for different generation and simulation concerns, those streams must remain independently restorable.

## 13.4 Checkpoint Metadata

A checkpoint should also retain enough metadata to validate its use later:

```text
Checkpoint
├── state
├── simulation tick
├── scenario identity
├── configuration identity/fingerprint
└── version metadata
```

The checkpoint metadata is not a replacement for configuration. It exists to ensure that the checkpoint is being restored or branched in a compatible context.

## 13.5 Checkpoint vs Snapshot

These concepts are deliberately different.

### Snapshot

A lightweight observation:

```text
tick = 5000
population = 47
food = 182
average_energy = 61.2
```

Used for metrics, graphs, analysis, and reporting.

### Checkpoint

A restorable simulation state.

Used for branching experiments, deterministic replay, experiment reproducibility, and future simulation persistence.

Snapshots may be recorded frequently. Checkpoints should be created deliberately.

## 13.6 Checkpoint Restoration

The framework must conceptually support:

```text
Simulation
   ↓
capture
   ↓
Checkpoint
   ↓
restore
   ↓
new Simulation
```

The restored simulation must be logically independent from the original simulation object.

Mutating the restored simulation must not mutate the source state.

## 13.7 Branching

A shared checkpoint should be capable of producing multiple independent simulation branches:

```text
               Checkpoint
               /        \
              /          \
          Run A          Run B
       config A        config B
```

Each branch must receive independent mutable state and independent runtime system objects.

## 13.8 Performance

The checkpoint API must hide the implementation mechanism.

The framework must not permanently depend on:

```python
copy.deepcopy(simulation)
```

As worlds become larger, checkpointing may eventually require serialization, structural copying, copy-on-write, shared immutable state, or another optimized strategy.

The public experiment architecture should remain independent of that implementation decision.

---

# 14. `metrics.py`

## Responsibility

Define and collect measurements from simulation state.

Metrics must be extensible. Adding a new metric should not require modifying the runner, comparison engine, or simulation.

## 14.1 Current Metric Categories

### World metrics

Examples:

```text
world width
world height
biome distribution
vegetation coverage
total food
```

### Population metrics

Examples:

```text
population
alive population
deaths
average age
```

### Agent-state metrics

Examples:

```text
average energy
average hunger
```

## 14.2 Future Metric Categories

### Biology

```text
births
deaths
reproduction rate
average trait values
trait variance
trait distributions
```

### Ecology

```text
food pressure
resource depletion
population density
carrying capacity proxies
```

### Social Systems

```text
settlement count
group size
social connectivity
communication frequency
```

### Culture

```text
cultural diversity
adoption rate
cultural persistence
```

## 14.3 Metric Definition

A metric should conceptually have:

```text
identifier
display name
unit
calculation
```

Metrics should not assume how or where they will be displayed.

Metrics must be read-only with respect to simulation state.

## 14.4 Sampling

The experiment system should support configurable sampling intervals:

```text
every tick
every 10 ticks
every 100 ticks
final state only
```

The framework should not automatically record every simulation tick.

## 14.5 Metric Time Series

A sampled metric should conceptually produce:

```text
[
    (tick_0, value_0),
    (tick_100, value_1),
    (tick_200, value_2),
    ...
]
```

This allows trajectory comparison, graphs, trend analysis, and event correlation.

---

# 15. `result.py`

## Responsibility

Define the data model representing the outcome of one run.

## 15.1 `RunResult`

A result should include:

```text
experiment identifier
run identifier
scenario identifier
run label
effective configuration
seed information
initial-state summary
final-state summary
metric time series
final metrics
event information
execution status
error information
```

## 15.2 Effective Configuration

The result must retain the effective configuration actually used by the run.

Example:

```text
Scenario:
    food growth = 1.0

Run B runtime override:
    food growth = 2.0

RunResult:
    effective food growth = 2.0
```

Analysis should not need to reconstruct this from the experiment specification.

## 15.3 Configuration Identity

For reproducibility and comparison, the result should also have access to a stable representation or fingerprint of the effective configuration.

This allows the framework to identify same versus different effective configurations without relying on object identity.

## 15.4 Result Independence

A completed `RunResult` should not depend on a live `Simulation` object.

The simulation can be destroyed after execution. The result remains valid.

## 15.5 Execution Status

A result should support at least:

```text
COMPLETED
FAILED
CANCELLED
```

Failure information should be retained without making the entire experiment object unusable.

One failed run should not automatically erase successful run results.

---

# 16. `comparison.py`

## Responsibility

Compare one or more completed run results.

It must operate on recorded results, not active simulations.

## 16.1 Comparison Metrics

The comparison system should support:

### Absolute difference

```text
B - A
```

### Relative difference

```text
(B - A) / A
```

when mathematically valid.

### Percentage difference

```text
relative difference × 100
```

### Final-state comparison

Compare metrics at the final compatible sampled tick.

### Trajectory comparison

Compare time-series values across the run.

## 16.2 N-Way Comparison

Comparison must support:

```text
A vs B
A vs B vs C
A vs B vs C vs D
...
```

Two-run comparison is the simplest case. The implementation must not be architecturally limited to a baseline and one variant.

## 16.3 Baseline

A comparison may optionally designate one result as a baseline. This is useful for reporting deltas.

Baseline is a reporting/analysis concept, not a requirement for the underlying result model.

## 16.4 Incompatible Comparisons

The comparison engine must detect mismatched data where appropriate, including:

- different metric sets,
- incompatible sampling intervals,
- different simulation durations,
- missing metrics,
- failed runs,
- incompatible metric types.

It should return a clear comparison error or partial comparison rather than silently producing misleading results.

---

# 17. `analysis.py`

## Responsibility

Perform higher-level analysis over results and comparisons.

The distinction is:

```text
Comparison
    = what is different?

Analysis
    = what can we infer from a collection of runs?
```

## 17.1 Current Analysis

The first implementation may remain simple.

Potential calculations:

```text
mean
median
minimum
maximum
range
variance
standard deviation
```

## 17.2 Future Replication Analysis

The framework should eventually support:

```text
condition A
    seed 1
    seed 2
    seed 3
    ...
    seed N

condition B
    seed 1
    seed 2
    seed 3
    ...
    seed N
```

Then analysis can aggregate mean outcome, variability, distribution, effect size, and robustness.

## 17.3 Parameter Sweeps

The architecture must eventually support parameter sweeps such as:

```text
mutation rate:
0.00
0.01
0.02
0.05
0.10
```

or:

```text
food growth:
0.5
1.0
1.5
2.0
3.0
```

Each condition becomes a run or run group.

The experiment framework must not require a new code path for every parameter sweep.

## 17.4 Replicates

Multiple independent seeds should be treated as distinct runs. They should be grouped by experimental condition for later analysis.

---

# 18. `reporting.py`

## Responsibility

Present experiment results to humans.

Reporting must consume `RunResult`, `Comparison`, and `Analysis`. It must not inspect the simulation directly.

## 18.1 Initial Output

The first report format should be terminal-friendly.

Example:

```text
EIDOLON EXPERIMENT
==================

Experiment:
Food Growth Comparison

Baseline:
1.0

Variant:
2.0

Duration:
5,000 ticks

                     BASELINE    VARIANT       Δ
Population               31          48      +17
Total Food              182         342     +160
Average Energy         61.2        73.8    +12.6
Average Hunger         38.5        22.1    -16.4
Deaths                    9           3       -6
```

## 18.2 Future Reporting Targets

The result/reporting architecture should later support JSON, CSV, graphs, charts, experiment summaries, HTML reports, and experiment dashboards.

Reporting formats should not change the underlying simulation or analysis models.

---

# 19. Events

Events are not one of the nine top-level modules but are an important framework capability.

The experiment framework should be able to consume structured simulation events when enabled.

## 19.1 Purpose

Metrics tell us:

> What happened?

Events can help answer:

> What happened when?

and eventually:

> What sequence of events caused the outcome?

## 19.2 Current/Future Event Examples

Current implementation may initially have very few events.

Future examples include:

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

The experiment framework must not require every simulation system to emit events immediately.

## 19.3 Event Storage

A run result may contain:

```text
metric time series
+
event records
```

Events should be optionally collected because event volume can become large.

---

# 20. Reproducibility

A reproducible run should be identifiable conceptually by:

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

The framework should therefore preserve sufficient metadata to reconstruct the experimental condition.

## 20.1 Deterministic Runs

For deterministic simulation systems, the same initial state, configuration, seed, and simulation code should produce the same trajectory.

## 20.2 Replicated Runs

When stochastic behavior is intentionally studied, different seeds should be treated as independent replicates.

The framework should distinguish controlled branching from independent stochastic replication.

---

# 21. Controlled Comparison Semantics

The preferred controlled-experiment workflow is:

```text
Create Scenario
      ↓
Resolve Scenario Configuration
      ↓
Generate Initial State
      ↓
Create Checkpoint
      ↓
      ┌───────────────────────────┐
      │                           │
      ▼                           ▼
    Run A                       Run B
  runtime config A            runtime config B
      │                           │
      ▼                           ▼
  Simulation A               Simulation B
      │                           │
      ▼                           ▼
 Result A                    Result B
      │                           │
      └─────────────┬─────────────┘
                    ▼
                Comparison
```

The critical property is:

```text
same initial state
+
different runtime condition
=
controlled trajectory comparison
```

---

# 22. Independent Replication Semantics

For robustness experiments:

```text
Scenario
   │
   ├── Seed 1 → independent initial state → Run
   ├── Seed 2 → independent initial state → Run
   ├── Seed 3 → independent initial state → Run
   ├── Seed 4 → independent initial state → Run
   └── ...
```

Each run independently generates its initial state. Results can then be grouped by condition.

---

# 23. Configuration Override Semantics

Experiment conditions should override configuration without mutating global `CONFIG`.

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
Run initialization overrides
      ↓
Run runtime overrides
      ↓
Effective EidolonConfig
```

The global configuration must remain unchanged.

The scenario configuration must remain unchanged after run resolution.

One run must not be able to alter another run's configuration.

This is important for parallel runs, reproducibility, nested experiments, test isolation, and future experiment scheduling.

---

# 24. Configuration Override Representation

The initial implementation should use a structured, explicit override representation.

Conceptually:

```text
initialization overrides:
    world.width = 50
    population.initial_agent_spawn_probability = 0.10

runtime overrides:
    vegetation.global_food_growth_multiplier = 2.0
    ai.food_weight = 1.5
```

The exact Python representation may use typed override objects, validated path/value pairs, or another explicit mechanism.

The representation must not require a second configuration class hierarchy.

---

# 25. Failure Handling

Experiments must tolerate individual run failures.

Example:

```text
10 requested runs

Run 1  ✓
Run 2  ✓
Run 3  ✓
Run 4  ✗
Run 5  ✓
...
```

The experiment should preserve successful results.

The failed run should contain status, error type, error message, run metadata, and, where useful, partial metrics.

Analysis should explicitly account for incomplete runs rather than silently ignoring them.

Configuration errors should ideally be detected before simulation execution.

---

# 26. Large-World Requirements

The architecture must remain viable for substantially larger future worlds:

```text
large terrain
many agents
many systems
long simulations
many experimental runs
```

Therefore:

1. Results should store summarized state rather than full simulation objects.
2. Metrics should be sampled rather than collected every tick by default.
3. Checkpoints should be explicit and potentially sparse.
4. Checkpoint implementation must remain replaceable.
5. Experiment code should not duplicate large simulation state unnecessarily.
6. Reporting should consume compact results rather than live worlds.
7. Configuration resolution should not require large-world duplication until a run actually needs its own state.

---

# 27. Serialization and Storage

The initial implementation may remain in-memory.

However, the data model should be serializable in the future.

Potential future outputs:

```text
experiment manifest
run metadata
effective configuration
metric series
event logs
checkpoint data
```

The experiment framework should not permanently depend on a specific storage mechanism.

Possible future backends include JSON, CSV, SQLite, databases, and binary checkpoint formats.

Storage is therefore a future implementation layer, not part of the simulation core.

---

# 28. Rendering Separation

The experiment framework must remain headless-compatible.

An experiment must be able to run without:

- opening Pygame,
- creating a window,
- drawing a frame,
- loading rendering assets.

Rendering is observational presentation, not simulation correctness.

Future experimental visualization may consume experiment results, but the core experiment runner must never depend on the renderer.

---

# 29. Future Experiment Observatory

The experiment framework should eventually support a higher-level visualization layer.

Potential UI:

```text
Experiment Observatory
│
├── Experiment metadata
├── Active configuration
├── Run selector
├── Population graph
├── Food graph
├── Energy graph
├── Trait distributions
├── Event timeline
├── Parameter comparison
└── World snapshots
```

This is intentionally a future consumer of experiment results. It is not part of the experiment engine.

---

# 30. Future Parameter Sweeps

A parameter sweep should conceptually transform:

```text
parameter = [
    value_1,
    value_2,
    value_3,
    value_4,
]
```

into:

```text
Run 1
Run 2
Run 3
Run 4
```

The rest of the framework should remain unchanged.

---

# 31. Future Multi-Factor Experiments

The architecture should support experiments where more than one parameter changes.

Example:

```text
food growth:
    1.0
    2.0

mutation:
    0.01
    0.05
```

producing four conditions:

```text
1.0 / 0.01
1.0 / 0.05
2.0 / 0.01
2.0 / 0.05
```

The experiment framework should treat these as normal runs with different effective configurations.

---

# 32. Future Trait and Evolution Experiments

After the agent phenotype system exists, the same framework should support experiments such as:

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
different metabolic distributions
```

without changing the experiment architecture.

The same system should be usable for births, deaths, phenotype distributions, mutation events, reproductive success, and population diversity.

---

# 33. Future Social and Civilization Experiments

Much later, the framework should still support:

```text
communication range
group formation
cooperation
settlement conditions
trade
cultural transmission
```

The experiment framework should not need new foundational abstractions for these systems.

Only new metrics, events, analysis functions, and reporting views should generally be required.

---

# 34. Non-Goals

The experiment framework is not responsible for:

- simulation logic,
- agent decision-making,
- world generation algorithms,
- biological rules,
- rendering,
- UI interaction,
- resource authority,
- or domain-specific game mechanics.

It observes and orchestrates simulations; it does not become the simulation.

The experiment framework also does not replace `config.py`.

---

# 35. Implementation Constraints

When implementing this design:

## Do

- keep modules focused,
- keep data models explicit,
- keep simulation independent,
- preserve deterministic behavior,
- validate invalid experiment specifications early,
- use isolated `EidolonConfig` instances for scenarios and runs,
- preserve the global `CONFIG` as the normal application's configuration,
- inject configuration explicitly into experiment-sensitive systems,
- support N runs internally,
- distinguish initialization overrides from runtime overrides,
- distinguish snapshots from checkpoints,
- keep reporting separate from analysis,
- design APIs for future serialization,
- make checkpoint restoration produce independent simulation state,
- keep normal application startup unchanged.

## Do not

- add experiment-specific branches to `Simulation`,
- create a second parallel configuration hierarchy,
- mutate global `CONFIG` to execute variants,
- use global configuration mutation as temporary experiment state,
- compare Pygame screenshots,
- deep-copy simulation objects as the permanent checkpoint mechanism,
- assume every experiment has exactly two runs,
- store every complete world state every tick,
- mix terminal formatting with simulation logic,
- put statistical analysis inside the runner,
- allow one run to share mutable configuration with another run,
- allow run-specific configuration overrides to leak into scenario configuration.

---

# 36. Supporting Simulation Refactor

The experiment framework requires a small architectural refactor of existing systems.

The goal is to replace hidden global configuration dependencies with explicit configuration dependencies.

Conceptually:

```text
Before:

Simulation
    ↓
global CONFIG


After:

Simulation
    ↓
EidolonConfig
```

The normal application provides `CONFIG`.

The experiment framework provides scenario/run-specific `EidolonConfig`.

The behavior of the simulation should remain unchanged when the same configuration values are supplied.

## 36.1 Systems Potentially Requiring Explicit Configuration

The implementation should audit and refactor systems including:

```text
Simulation
FoodSystem
AgentGenerator
FoodGenerator
BiomeClassifier
vegetation density
AI decision functions
```

and any future system that directly reads the global `CONFIG`.

## 36.2 Backward Compatibility

Where practical, existing constructors and functions should continue to work with the normal application path.

A default may use the normal global `CONFIG` where necessary during the transition, but experiment execution must explicitly provide its isolated configuration.

The final goal is that experiment-sensitive behavior has no hidden dependency on the global `CONFIG`.

---

# 37. Initial Implementation Scope

The first implementation should provide a complete and useful experimental loop without prematurely implementing every future feature.

The minimum complete loop is:

```text
ExperimentSpec
    ↓
Scenario
    ↓
Resolve isolated scenario configuration
    ↓
Initial State
    ↓
Create Checkpoint
    ↓
Run A / Run B / ... / Run N
    ↓
Metric Sampling
    ↓
RunResult[]
    ↓
Comparison
    ↓
Analysis
    ↓
Terminal Report
```

The first implementation should also establish the correct abstractions for:

- N-run experiments,
- shared-checkpoint experiments,
- independent initialization,
- configuration overrides,
- isolated configuration instances,
- deterministic seeds,
- result metadata,
- checkpoint representation,
- checkpoint restoration,
- metric registration,
- and future events.

The framework should be useful immediately while remaining extensible.

---

# 38. Initial Metrics

The first implementation should begin with a small set of stable metrics.

## World

- world dimensions,
- total food,
- vegetation coverage,
- biome distribution.

## Population

- alive population,
- total population,
- average age,
- deaths.

## Agent State

- average energy,
- average hunger.

These metrics may be expanded later.

---

# 39. Initial Experiment Example

A simple controlled experiment should look conceptually like:

```text
Experiment:
    Food Growth Comparison

Scenario:
    seed = 1078
    world = 30 × 20

Base configuration:
    global_food_growth_multiplier = 1.0

Runs:

    baseline
        initialization overrides = {}
        runtime overrides = {}

    high_food
        initialization overrides = {}
        runtime overrides:
            global_food_growth_multiplier = 2.0

Initialization:
    SHARED_CHECKPOINT

Duration:
    5000 ticks

Sample interval:
    100 ticks
```

Execution should conceptually be:

```text
Scenario.config
      ↓
Generate initial world
      ↓
Generate initial resources
      ↓
Generate initial population
      ↓
Create checkpoint
      ↓
          ┌─────────────────────┐
          │                     │
          ▼                     ▼
    Run baseline          Run high_food
     config A                config B
          │                     │
          ▼                     ▼
      Result A               Result B
          │                     │
          └──────────┬──────────┘
                     ▼
                 Comparison
```

The output should provide run metadata, effective configuration, final metrics, metric deltas, and time-series data.

---

# 40. Initial Test Strategy

The experiment framework must include tests covering the current architecture.

At minimum:

## 40.1 Identical Runs

```text
same scenario
same configuration
same seed
same initial state
        ↓
identical trajectory
```

## 40.2 Controlled Runtime Fork

```text
same checkpoint
same initialization
different runtime configuration
        ↓
independent trajectories
```

## 40.3 Configuration Isolation

Verify that changing Run A's configuration does not change global `CONFIG`, `Scenario.config`, or Run B's configuration.

## 40.4 Independent Seeds

Verify:

```text
same scenario
different seeds
        ↓
independent initial states
```

## 40.5 N-Run Execution

Verify:

```text
N RunSpecs
    ↓
N RunResults
```

## 40.6 Checkpoint Restoration

Verify:

```text
Simulation A
    ↓
checkpoint
    ↓
restore
    ↓
Simulation B
```

and that continuing both from the same checkpoint with the same effective configuration produces equivalent trajectories.

## 40.7 Checkpoint Isolation

Verify that a run restored from a checkpoint can mutate its world and agents without changing another run restored from the same checkpoint.

## 40.8 Metrics

Verify:

- requested metrics are collected,
- sampling intervals are respected,
- final metrics are available,
- metric calculations do not mutate simulation state.

## 40.9 Comparison

Verify:

- absolute difference,
- relative difference,
- percentage difference,
- final-state comparison,
- N-way comparison,
- incompatible comparison detection.

## 40.10 Failure Handling

Verify that one failed run does not erase successful results from other runs.

---

# 41. Success Criteria

The feature is considered complete when:

1. Two runs can be executed from one shared initial checkpoint.
2. Two runs can intentionally use independent initialization.
3. Run configuration overrides do not mutate global configuration.
4. Scenario configuration remains isolated from individual run configuration.
5. A run produces a durable `RunResult` independent of the live simulation.
6. Metrics can be sampled over time.
7. Two or more results can be compared.
8. Comparisons can calculate meaningful deltas.
9. A readable terminal report can be produced.
10. The experiment system runs without Pygame.
11. Deterministic runs remain reproducible.
12. Failed runs do not destroy successful results.
13. The core simulation has no dependency on the experiment package.
14. The architecture does not assume exactly two runs.
15. Configuration-sensitive systems can execute using an explicitly supplied `EidolonConfig`.
16. The normal application still runs through the existing global `CONFIG`.
17. Checkpointing is represented as a proper abstraction rather than a raw deep-copy shortcut.
18. Checkpoint restoration produces independent mutable simulation state.
19. Initialization-affecting and runtime-affecting overrides are explicitly distinguished.
20. Shared-checkpoint experiments reject incompatible initialization changes.
21. The framework is structured so future trait, reproduction, mutation, social, and civilization experiments can use it without a foundational redesign.

---

# 42. Long-Term Design Goal

The final goal is not merely:

> "Compare two worlds."

The goal is:

> **Provide a general, reproducible, scalable experimental framework for studying the behavior of Eidolon's evolving simulated worlds.**

The intended progression is:

```text
Global configuration
      ↓
Scenario configuration
      ↓
Experiment
      ↓
Run-specific configuration
      ↓
Initial state / checkpoint
      ↓
Runs
      ↓
Metrics + Events
      ↓
Results
      ↓
Comparison
      ↓
Analysis
      ↓
Scientific / visual reporting
```

This system should remain useful as Eidolon evolves from:

```text
world
→ resources
→ agents
```

into:

```text
world
→ climate
→ resources
→ populations
→ agent biology
→ reproduction
→ inheritance
→ mutation
→ memory
→ communication
→ social systems
→ culture
→ civilization
```

The experiment framework should grow with the simulation without becoming part of the simulation itself.

The configuration system should likewise remain a single coherent model rather than splitting into separate normal-simulation and experiment-specific configuration hierarchies.
