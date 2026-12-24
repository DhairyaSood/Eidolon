# ADR-002: Performance Profiling and Optimization Strategy

**Date:** 2026-12-22  
**Status:** Proposed  
**Author:** AI Agent  
**Related Tasks:** B-01, B-02, B-03 to B-07

## Context

After implementing the benchmark harness (B-01), we need to identify performance bottlenecks in the simulation to meet the scale targets:

| Target | World Size | Agents | Required TPS |
|--------|------------|--------|--------------|
| Target | 128x128 | 1,000 | 100 |
| Mid | 256x256 | 5,000 | 30 |
| Stretch | 384x384 | 10,000 | 10 |

## Problem

The current simulation is slow and will not meet the scale targets. Early profiling of the baseline_56x56_200 scenario shows:

| Subsystem | Time per Tick | % of Total |
|-----------|---------------|------------|
| Agent update | ~148ms | ~63% |
| Flora spread | ~62ms | ~26% |
| Reproduction | ~22ms | ~9% |
| Growth | ~3.5ms | ~1.5% |
| Clock advance | minimal | ~0.5% |

Expected suspects identified in task description:
1. `FoodSystem.grow` and `spread` iterating all tiles in Python
2. Per-tick occupancy index rebuild
3. `find_visible_food` scanning a square of `Tile` objects per agent
4. All-pairs or neighbour scanning in reproduction
5. Mortality rolls
6. The renderer (not applicable in headless mode)

## Options Considered

### Option 1: Optimize agent update first
- Replace `OccupancyDict` with NumPy int32 array (B-04)
- Vectorize `find_visible_food` using array slicing (B-05)
- **Pros:** Direct impact on largest bottleneck
- **Cons:** Requires careful implementation

### Option 2: Optimize flora spread first
- Use NumPy array operations instead of Python loops
- Pre-compute suitability masks
- **Pros:** Simple array operations
- **Cons:** Not the largest bottleneck

### Option 3: Optimize reproduction discovery first
- Use occupancy grid for neighbour scanning (B-04)
- **Pros:** Eliminates all-pairs behavior
- **Cons:** Smaller impact than agent update

## Decision

**Fix order (largest share first):**

1. **B-04: Occupancy grid** - Replace occupancy dict with int32 array
   - Impact: ~63% of tick time
   - Enables fast neighbour checks for reproduction
   
2. **B-05: Fast perception** - Vectorize food scan
   - Impact: Part of agent update
   - Uses array slicing instead of Tile object scanning

3. **B-03: World field arrays** - Store world layers as NumPy arrays
   - Impact: Enables vectorized food growth
   - Makes flora spread faster

4. **B-06/B-07: Agent storage** - Review after B-03 to B-05
   - If 5,000 agents still not meeting target, implement struct-of-arrays

5. **B-02: Profile with pspy** - Validate assumptions
   - Run cProfile on 1,000 agent case
   - Confirm actual bottlenecks

## Consequences

### Positive
- Systematic optimization approach
- Data-driven decisions based on profiling
- Each optimization builds on previous work

### Negative
- Optimizations must maintain determinism
- May require significant refactoring

## Verification

- Profile 1,000 agent case with cProfile
- Confirm agent update is indeed the largest bottleneck
- Measure improvement after each optimization
- Target: 1,000 agents at 100+ TPS, 5,000 agents at 30+ TPS

## References

- Benchmark harness: `benchmarks/bench_sim.py`
- Scale targets: Section 2 of Master Build Guide