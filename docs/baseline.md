# Eidolon Baseline

Baseline: Python 3.11.9, pytest 9.1.1, 191 passing tests.

## Current Phase
Phase A: Foundation hardening (Sprint 1)

## Architecture

The engine is built first, with viewers and web layers that only read state.

## Key Systems

### Core
- `eidolon/core/` - simulation core, RNG streams, clock
- `eidolon/world/` - world generation and state
- `eidolon/agents/` - agent state and biology

### Simulation
- Deterministic procedural world generation (Perlin noise)
- Environment-aware flora and food placement
- Autonomous agents with needs (hunger, energy, age)
- Sexual reproduction with lineage tracking
- Event logging with ring buffer and optional disk sink

### Persistence
- `persistence/snapshot.py` - gzip-compressed JSON snapshots
- Snapshots preserve complete simulation state for exact restoration

### Experiments
- Checkpoint-based experiment framework
- Metrics collection and comparison
- Statistical analysis capabilities

## Running the System

```bash
# Run tests
python -m pytest tests -q

# Run headless simulation
python -m eidolon.run --seed 42 --ticks 1000 --out results/run1

# Run an experiment
python experiments/run.py <experiment_name>
```

## Development

```bash
# Install in editable mode
python -m pip install -e .[dev]

# Lint
ruff check src/

# Type check (partial)
mypy src/eidolon/core/
```