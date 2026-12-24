# ADR-003: Agent Storage Decision

## Context
Following the implementation of World Field Arrays (B-03), Occupancy Grids (B-04), and Fast Perception (B-05), we benchmarked the simulation performance with 1,000 agents on a 128x128 world.

## Decision
We decide to **keep agent objects** as Python classes rather than moving to a strict Struct-of-Arrays (SoA) layout for agents at this stage. 

## Rationale
1. Peak memory usage is exceptionally low (~11.9 MB for 1,000 agents).
2. The primary bottlenecks were world grid interactions and perceptions, which are now successfully vectorized via NumPy arrays.
3. Keeping agent objects preserves code readability and direct compatibility with agent behaviors and trait inheritance without complex serialization overhead.

## Consequences
- Agent objects remain instantiated as Python classes.
- If scaling requirements in Phase B stretch targets (10,000 agents) require further acceleration, agent needs updates can be vectorized later.
