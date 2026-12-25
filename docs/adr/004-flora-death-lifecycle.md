# ADR-004: Flora Death Lifecycle and FLORA_DEATH RNG Stream

**Date:** 2026-12-25
**Status:** Accepted
**Author:** AI Agent
**Related Tasks:** C-01

## Context

The simulation needs flora death mechanics to create ecological pressure and prevent flora from filling all suitable tiles. Per C-01 in the Master Build Guide, each tick computes death probability:

```
p = base_death_probability * (1 + unsuitability_multiplier * (1 - suitability))
```

where `suitability` is from `get_flora_suitability(tile, rule)` for the tile's current climate.

## Problem

Adding flora death requires:
1. A new `FloraLifecycleConfig` with `enabled` flag, `base_death_probability`, and `unsuitability_multiplier`
2. A new `FLORA_DEATH` RNG stream for deterministic death rolls
3. The `FoodSystem.die()` method called in `Simulation.step()`

Adding a new RNG stream changes the state digest because `state_digest()` serializes all stream states from `RngStreamName.all_streams()`. Existing golden tests must be regenerated.

## Options Considered

### Option 1: Add FLORA_DEATH to RngStreamName.all_streams()
- **Pros:** Clean separation of concerns, death uses its own stream per section 3.2 rules
- **Cons:** Changes golden digests, requires ADR and regeneration

### Option 2: Use existing FLORA_SPREAD stream for death
- **Pros:** No digest change
- **Cons:** Violates section 3.2 rule "Never share a stream between subsystems", death and spread probabilities interact unpredictably

## Decision

**Option 1:** Add `FLORA_DEATH = "flora_death"` to `RngStreamName` and include in `all_streams()`. Regenerate golden digests.

- `FloraLifecycleConfig.enabled` defaults to `False`, so existing behavior is unchanged when disabled
- When disabled, `die()` returns immediately without consuming any random numbers
- When enabled, death draws from FLORA_DEATH stream in row-major order of flora tiles

## Consequences

### Positive
- Follows section 3.2: each subsystem has its own stream
- Follows section 3.4: feature flag with default off preserves existing behavior
- Deterministic: same seed gives same death pattern

### Negative
- Golden digests changed (regenerated in this commit)
- Any code serializing RNG states needs to account for the new stream entry

## Verification

- All 231 tests pass (2 skipped for unmeasured baselines)
- Golden digests regenerated for seeds 1, 2, 3
- `test_flora_death_disabled_is_noop` confirms disabled path consumes no RNG
- `test_flora_death_disabled_no_rng_consumption` confirms no RNG advancement when disabled

## References

- Master Build Guide Section 3.2 (RNG streams), 3.4 (feature flags), 3.9 (behaviour change policy)
- C-01 task details in Phase C of Master Build Guide
