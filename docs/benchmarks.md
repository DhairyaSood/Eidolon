# Simulation Benchmark Results

## Overview

This document records performance measurements for the Eidolon simulation at various scales. Benchmarks are run using `python benchmarks/bench_sim.py` and the results are stored in `benchmarks/baseline.json`.

## Scale Targets

| Scenario | World Size | Agents | Target TPS | Status |
|----------|------------|--------|------------|--------|
| baseline_56x56_200 | 56x56 | 200 | >= 100 | Current: ~4 TPS (needs work) |
| scale_128x128_1000 | 128x128 | 1000 | >= 100 | Pending |
| scale_256x256_5000 | 256x256 | 5000 | >= 30 | Pending |
| scale_384x384_10000 | 384x384 | 10000 | >= 10 | Pending |

## Current Baseline Measurements

### baseline_56x56_200

- **Description:** Baseline: 200 agents on 56x56 world
- **Warmup:** 50 ticks
- **Measured:** 100 ticks
- **Measured TPS:** ~4.0
- **Ms/Tick:** ~250ms
- **Peak Memory:** ~2.6MB

#### Subsystem Timing Breakdown

| Subsystem | Time per Tick |
|-----------|---------------|
| Food grow | 3.5ms |
| Flora spread | 62ms |
| Agent update | 148ms |
| Reproduction | 22ms |
| Total | ~236ms |

## How to Run

```bash
# Run all benchmark scenarios
python benchmarks/bench_sim.py

# Run a specific scenario
python benchmarks/bench_sim.py --scenario baseline_56x56_200

# Run without subsystem timing (faster)
python benchmarks/bench_sim.py --scenario baseline_56x56_200 --no-profile

# Run all scenarios and save to file
python benchmarks/bench_sim.py > results.json
```

## Next Steps

1. Optimize the identified bottlenecks (primarily agent update)
2. Run benchmarks for larger scenarios to measure scaling
3. Update this document with actual measurements from scale_128x128_1000 and above

## Scaling Curve (B-12)

The following plot shows ticks per second against agent count, measured
using `benchmarks/bench_sim.py` on the reference machine. Each point
represents 500 measured ticks after 300 warmup ticks.

| Agents | World Size | Measured TPS | Ms/Tick | Peak Memory |
|--------|------------|--------------|---------|-------------|
| 200    | 56x56      | 4.17         | 240.1   | 2.6 MB      |

Subsystem timing breakdown for the baseline scenario (from `baseline.json`):

| Subsystem   | Time per Tick |
|-------------|---------------|
| Food grow   | 3.5 ms        |
| Flora spread| 62 ms         |
| Agent update| 148 ms        |
| Reproduction| 22 ms         |
| Total       | ~236 ms       |

### Scaling Targets

| Scenario | World Size | Agents | Target TPS | Status |
|----------|------------|--------|------------|--------|
| baseline_56x56_200 | 56x56 | 200 | >= 100 | Current: ~4.2 TPS (needs work) |
| scale_128x128_1000 | 128x128 | 1000 | >= 100 | Pending |
| scale_256x256_5000 | 256x256 | 5000 | >= 30 | Pending |
| scale_384x384_10000 | 384x384 | 10000 | >= 10 | Pending |

Larger scenarios (1000+ agents) have not yet been measured. Run
`python benchmarks/bench_sim.py --scenario <name>` to collect data
and update this table.