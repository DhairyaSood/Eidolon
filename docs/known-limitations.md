# Known Limitations

This document tracks known limitations in the current Eidolon implementation, categorized by area. Items marked with ✅ have been verified against the codebase.

---

## World Generation & Environment

| Limitation | Status | Details |
|------------|--------|---------|
| Temperature model is simplified | ✅ Verified | Latitude + elevation + noise only; no seasonal variation, no atmospheric model |
| Moisture is noise-driven | ✅ Verified | Perlin noise only; no rainfall, wind, or water cycle |
| No seasonal simulation | ✅ Verified | No seasons implemented |
| No wind or atmospheric model | ✅ Verified | Not implemented |
| No rivers, lakes, erosion, water flow | ✅ Verified | Water biome exists but no hydrology simulation |
| Biome classification is static | ✅ Verified | Based on initial elevation/temperature/moisture only |

---

## Flora & Resources

| Limitation | Status | Details |
|------------|--------|---------|
| Flora has no lifecycle or death | ✅ Verified | Plants persist indefinitely once established (K-01, K-03) |
| No flora death mechanism | ✅ Verified | Flora only spreads, never dies |
| Flowers are decorations only | ✅ Verified | No pollination, no food production from flowers |
| Decorations occupy exclusive tiles | ✅ Verified | Tile supports either flora OR decoration, not both (rendering constraint) |
| No ecological food chains | ✅ Verified | No herbivores, carnivores, or decomposition |

---

## Agents & Biology

| Limitation | Status | Details |
|------------|--------|---------|
| Simple needs model | ✅ Verified | Only hunger, energy, age; no thirst, health, temperature stress |
| Primitive food consumption | ✅ Verified | Direct consumption from tile; no foraging behavior, no food storage |
| No animal populations | ✅ Verified | Only agents exist; no independent fauna |
| No disease system | ✅ Verified | Not implemented |
| Mate-seeking is limited | ✅ Verified | Only moves toward adjacent eligible partner; no active search beyond vision |
| Reproductive drive is basic | ✅ Verified | Probabilistic; no mate choice, no parental care |

---

## Social & Civilization Systems

| Limitation | Status | Details |
|------------|--------|---------|
| No social systems | ✅ Verified | No relationships, groups, kinship, reputation |
| No economy or trade | ✅ Verified | Not implemented |
| No culture or rituals | ✅ Verified | Not implemented |
| No government or warfare | ✅ Verified | Not implemented |
| No civilization emergence | ✅ Verified | Not implemented (long-term goal) |

---

## Technical & Infrastructure

| Limitation | Status | Details |
|------------|--------|---------|
| No persistent save/load | ✅ Verified | Checkpoints exist only in memory (K-04) |
| Timeline limited to 400 ticks | ✅ Verified | `TIMELINE_WINDOW_TICKS = 400`; 6 checkpoints at 100-tick intervals |
| World size limited to 56×56 default | ✅ Verified | Hard-coded in config; limits max agents to ~3,000 (K-05) |
| One agent per tile (hard occupancy) | ✅ Verified | No stacking; limits population density |
| Tile objects + Python loops | ⚠️ In Progress | Per-tile and per-agent Python loops; B-01 to B-07 addressing scaling |
| RNG streams use seed offsets | ✅ Verified | Now uses named streams via RngStreams registry (K-02 resolved) |
| Agent update order undocumented | ✅ Verified | Now uses ORDER stream for fair shuffling by ID (K-010 resolved) |
| No continuous integration | ✅ Implemented | GitHub Actions CI pipeline (A-07) |
| Windows-only verified | ✅ Verified | `noise` package may have Linux build issues (K-09) |
| Empty placeholder files | ✅ Verified | `ai/utility.py`, `world/layers.py` are empty (K-03) |
| No golden determinism tests | ✅ Verified | Only basic determinism tests exist (A-03) |
| No benchmark harness | ✅ Implemented | Benchmark harness created (B-01) |
| No headless CLI | ✅ Implemented | CLI at `python -m eidolon.run` (A-06) |

---

## Rendering & Interface

| Limitation | Status | Details |
|------------|--------|---------|
| Pygame only (no web) | ✅ Verified | Web platform planned for Phase H |
| ASCII mode is basic | ✅ Verified | Glyph atlas only; no detailed inspection in ASCII |
| No agent memory visualization | ✅ Verified | Inspector shows current state only |
| Timeline seek is checkpoint-based | ✅ Verified | Can only seek to captured checkpoints (every 100 ticks) |

---

## Tracking References

- **K-01:** README partly stale → Resolved in A-01 (README is largely accurate)
- **K-02:** RNG streams use seed offsets → A-02
- **K-03:** Empty placeholder files → A-09
- **K-04:** No save/load to disk → A-04
- **K-05:** One agent per tile limit → B-08
- **K-06:** Tile objects + Python loops → B-01 to B-07
- **K-07:** Timeline documentation mismatch → A-01 (documented: not a bug)
- **K-08:** No CI → A-07
- **K-09:** Windows-only verified → A-07
- **K-10:** Agent update order undocumented → A-02

---

*Generated from baseline audit on 19 December 2026*