# Eidolon Architecture

A systems-first world simulation with layered architecture.

## High-Level Flow

```
                    World Seed
                        │
                        ▼
                World Generation
                        │
            ┌───────────┼───────────┐
            ▼           ▼           ▼
        Elevation    Temperature    Moisture
            │           │           │
            └───────────┼───────────┘
                        ▼
                     Biomes
                        │
            ┌───────────┴───────────┐
            ▼                       ▼
        Flora                Decorations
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
```

## Layering

Dependencies point in one direction only:

```
config ← world, agents ← systems and ai ← core ← interface, rendering, experiments, apps
```

## Core Layers

### Engine (no external dependencies)
- `eidolon/core/` - simulation core, RNG streams, clock
- `eidolon/world/` - world generation and state  
- `eidolon/agents/` - agent state and biology
- `eidolon/generate/` - procedural generation

### Systems
- `eidolon/core/simulation.py` - orchestrates simulation steps
- `eidolon/core/food_system.py` - manages food growth and consumption
- `eidolon/core/events.py` - typed event log
- `eidolon/persistence/snapshot.py` - save/load to disk

### Experiments
- `eidolon/experiments/` - checkpoint-based experiment framework
- Metrics collection and comparison
- Statistical analysis capabilities

## Viewer Layer (reads snapshots only)
- `eidolon/rendering/` - Pygame renderer
- `eidolon/interface/` - controls and UI
- `eidolon/main.py` - entry point

Note: Engine code never imports pygame or web libraries.

## Data Flow

1. **Generation**: World is generated deterministically from seed
2. **Initialization**: Agents are spawned with inherited traits
3. **Simulation**: Each tick updates all systems in fixed order
4. **Observation**: Renderer consumes state without modifying it

## Persistence

- Snapshots use gzip-compressed JSON
- Full state restoration for exact reproducibility
- Checkpoints enable experiment branching