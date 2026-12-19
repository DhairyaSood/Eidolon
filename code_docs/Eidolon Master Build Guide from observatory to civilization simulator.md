# Eidolon Master Build Guide

*From Field Observatory to civilization simulator. Guide revision 3, written and expanded 19 December 2026. Baseline: the “Eidolon: Current Project State” document (176 passing tests, Python 3.11.9, pytest 9.1.1). Target: polished demo by mid-July 2027.*

## At a glance

The engine is built first, the viewers and web layer only read its snapshots, and release v1.0 lands in July 2027.

*Chart: Engine phases A to F finish by 9 May; the web platform gets sprints 11 to 14 (roadmap · 10 rows, 6 checkpoints)*

Phases A to F build the engine, G or T-lite adds emergent practices, H builds the web platform and I polishes the release. The v2.0 phases follow it.

*Diagram: Viewers read snapshots; the engine imports nothing from them (architecture · viewers, hosts, interface layer, engine core)*

The local viewer process and the web worker both host the same session interface, which steps the engine and publishes snapshots.

### Where to find what

| Need | Go to |
| --- | --- |
| Rules for AI agents, task card, report format | Section 0, Appendix F, Appendix Q (AGENTS.md template) |
| Where the project stands today | Section 1 |
| Targets and success criteria | Section 2 |
| Engineering and cross-cutting policies | Sections 3 and 23 |
| Calendar, checkpoints, scope, capacity | Sections 4 and 22, Appendices M and N |
| Build the engine (v1.0) | Phases A to F: sections 5, 6, 8, 9, 10, 11; Track X is section 7 |
| Belief and ritual, or technology (choose one for v1.0) | Section 12 or section 17 |
| Web platform and release | Sections 13 and 14 |
| Review additions | Sections 16 and 23 |
| After July (v2.0) | Sections 15, 17 to 21, 24 and 25 |
| Tests, experiments, configuration, ADRs, risks | Appendices A to E and I to L |
| Learning plan, setup and troubleshooting | Appendices O and P |
| Your first ten days | Appendix G |

## 0. Purpose and how to use this guide

This guide is the single ordered plan for turning the current Eidolon codebase into a large-scale, well-tested, emergent civilization simulator with an interactive web demo. It is written for two readers:

1. **The owner** (a B.Tech student learning along the way, working about 10 to 15 hours per week).
2. **Any AI coding agent** that is asked to implement a task from this guide. Every task is written so that an agent with no prior context can execute it by following the rules in section 0.1.

### Owner decisions that shape this plan

| Question | Owner’s answer | Consequence in this plan |
| --- | --- | --- |
| Weekly time | 10 to 15 hours | 14 two-week sprints of about 25 hours each, roughly 350 hours total |
| July demo focus | Best of both: strong engine and web demo | Engine first until May, web platform in May and June, polish in late June and July |
| Agent scale | As many as possible, smooth, not laggy | A whole phase (B) is spent on scale and smoothness, with measurable targets |
| Tests | Cover every part | A per-module test catalog (Appendix A) and a coverage gate in CI |
| Experiments | A big experiment framework | A dedicated experiment track (Track X) and a catalog of 30+ named experiments (Appendix B) |

### 0.1 Rules for AI coding agents (read at the start of every session)

1. **Inspect before you change.** Run `git status`, `git log -5 --oneline`, read `pyproject.toml`, and run `python -m pytest -q`. Record the number of passing tests. You may not finish a task with fewer passing tests than you started with, unless the task explicitly says a test is being replaced, and you state why.
2. **One task card at a time.** Work only on the task ID you were given (for example `B-04`). Do not start the next task, even if it looks easy.
3. **Never invent code that exists.** If this guide mentions a file that does not exist, create it only if the task says “create”. Otherwise stop and report the mismatch. Read the real source before assuming a function signature.
4. **Preserve behaviour.** New mechanisms are behind a config flag whose default reproduces the previous behaviour exactly. Flip defaults to “on” only in a separate commit after the stage gate passes.
5. **Determinism is sacred.** Never use the global `random` module, wall-clock time, `hash()` of strings, or iteration order of a `set` or of objects. Use the named RNG streams (see 3.2). Sort anything that comes from a set or dictionary before it influences the simulation.
6. **Config lives in `config.py`.** Every new parameter goes into a dataclass with a default, a type, and validation in `validate()`, plus a test in `tests/config/`. No magic numbers in logic.
7. **Tests ship with the code.** Each task lists required tests. Write them in the same change. A task without its tests is not done.
8. **Measure before optimizing.** Performance changes need a before and after number from the benchmark harness (task B-01). Quote both in your report.
9. **Keep the engine independent.** Code under `src/eidolon/` must never import `pygame`, `fastapi`, `redis`, or `sqlalchemy`, except inside `rendering/`, `interface/` and the future `apps/`.
10. **Document as you go.** Update `CHANGELOG.md`, the relevant file in `docs/`, and write an ADR when you make an architectural choice (template in 3.8).
11. **Stop and ask the owner** when: a requirement is ambiguous, a change would alter existing simulation results without an approving ADR, a benchmark regresses by more than 10 percent, or a task needs a new dependency not listed in this guide.
12. **Do not overclaim.** Never write in the README or any document that a feature exists unless it is implemented and a test or experiment verifies it.

### 0.2 Task card template (every task in this guide follows it)

- **ID and title.**
- **Goal.** One sentence.
- **Files.** Which files to create or edit.
- **Details.** The design, with formulas and defaults.
- **Tests.** The tests that must exist and pass.
- **Done when.** Observable acceptance condition.

### 0.3 Report format an agent must end each task with

```
Task: <ID> <title>
Changed files: <list>
Tests: <before count> -> <after count>, all passing: yes/no
Benchmarks (if relevant): <before> -> <after>
Config added: <names and defaults>
Determinism: golden tests unchanged / regenerated (reason)
Docs updated: <list>
Open questions or risks: <list>
```

### 0.4 Branches and commits

- One branch per task: `task/B-04-occupancy-grid`.
- Commit messages: `B-04: replace occupancy dict with array (tests: +6)`.
- After every phase gate passes, tag the commit: `phase-A-done`, `phase-B-done`, and so on.
- Squash-merge into `main` only when CI is green.

### 0.5 Priority tiers

Every task is tagged **Must**, **Should** or **Stretch**. If the schedule slips, cut Stretch first, then Should. Never cut tests, documentation or the benchmark gates.

---

## 1. Baseline and known issues

### 1.1 What exists (verified from the state document)

| Area | Status |
| --- | --- |
| World generation (elevation, temperature, moisture, biomes) | Done |
| Flora, decorations, food growth and flora spreading | Done |
| Agents: needs, perception, utility food targeting, wander and mate seeking | Done |
| Sexual reproduction, midpoint inheritance, mutation, lineage identity | Done |
| Stochastic mortality | Done |
| Experiment framework: scenarios, checkpoints, metrics, runner, comparison, analysis | Done (in memory only) |
| Pygame observatory: camera, layers, ASCII mode, inspector, timeline | Done |
| Seasons, weather, flora death, fauna, disease, social systems, save to disk | Not implemented |

### 1.2 Known issues to resolve (tracked as K-numbers, fixed in Phase A and B)

| ID | Issue | Why it matters | Fixed by |
| --- | --- | --- | --- |
| K-01 | README is partly stale | False claims hurt credibility | A-01 |
| K-02 | RNG streams are derived as `seed + 4`, `+5`, `+6`, `+7`. Offsets 1 to 3 are unused and the state document says “four” streams but lists five | Fragile: adding a stream risks collisions and order dependence | A-02 |
| K-03 | `ai/utility.py` and `world/layers.py` are empty placeholders | Dead files confuse readers and agents | A-09 |
| K-04 | No save or load to disk. Checkpoints exist only in memory | Needed for web persistence, replay and long experiments | A-04 |
| K-05 | One agent per tile (hard occupancy) on a 56 by 56 world, so at most about 3,000 agents and realistically a few hundred | Thousands of agents need a much bigger world | B-08 |
| K-06 | `Tile` objects and per-agent Python loops. Scaling is unmeasured and probably poor | The main scale risk | B-01 to B-07 |
| K-07 | Timeline: the state document says 6 checkpoints every 100 ticks but also “400 ticks of history” | Documentation or code mismatch | A-01 |
| K-08 | No continuous integration | Regressions go unnoticed | A-07 |
| K-09 | Verified only on Windows. The `noise` package may be hard to build on Linux | Deployment will run Linux | A-07 |
| K-10 | Agent update order within a tick is not documented | A fixed order gives early agents an unfair advantage | A-02 |

---

## 2. Targets and success criteria

All numbers below are **targets**. Task B-01 measures the real baseline on the owner’s machine and the targets are then confirmed or adjusted by ADR. Record the reference machine (CPU, RAM, OS, Python version) in `docs/benchmarks.md`.

| Area | Target | How it is verified |
| --- | --- | --- |
| Scale (headless) | 1,000 agents on 128 by 128 at 100 ticks per second or better | `benchmarks/bench_sim.py` |
| Scale (headless) | 5,000 agents on 256 by 256 at 30 ticks per second or better | same |
| Scale (stretch) | 10,000 agents on 384 by 384 at 10 ticks per second or better | same |
| Smoothness | Viewer renders at 60 FPS with 5,000 agents; simulation runs in a separate process so render never waits for a tick | Manual FPS counter plus an automated frame-time test |
| Memory | Under 1.5 GB at 10,000 agents | Benchmark records peak memory |
| Tests | Every package has tests; line coverage at least 90 percent for `src/eidolon` excluding `rendering/` and `apps/`; branch coverage at least 80 percent | `pytest --cov` in CI |
| Experiments | At least 30 named experiments, each reproducible with one command, each with a stored result and plot | `experiments/` catalog |
| Determinism | Same seed and config gives byte-identical state digests at any tick, on Windows and Linux | Golden tests |
| Web demo | Visitor creates a world, runs it, inspects agents and views charts, with 1,000 or more agents streamed smoothly | Playwright smoke test and manual demo script |
| Documentation | README, architecture overview, ADRs, benchmarks, results, known limitations | `docs/` checklist in Phase I |

---

## 3. Engineering rules (apply to every phase)

### 3.1 Layering

Dependencies point in one direction only:

`config` <- `world`, `agents` <- `systems` and `ai` <- `core` <- `interface`, `rendering`, `experiments`, `apps`

The engine (everything except `interface/`, `rendering/` and `apps/`) has no knowledge of any viewer. Viewers read **snapshots**, never live engine objects, once Phase B finishes.

### 3.2 Deterministic RNG streams

Current streams are derived with fixed offsets. Replace this with a registry (task A-02):

```python
# src/eidolon/core/rng.py  (to create)
class RngStreams:
    def __init__(self, seed: int): ...
    def get(self, name: str) -> random.Random:
        # derive a stable 64-bit seed from sha256(f"{seed}:{name}")
```

Rules:

- Stream names are constants in one enum: `WANDER`, `REPRODUCTION`, `MUTATION`, `MORTALITY`, `FLORA_SPREAD`, `ORDER`, `CLIMATE`, `FLORA_DEATH`, `SOCIAL`, `CULTURE`, `BELIEF`.
- Adding a stream never changes any existing stream. That is the whole point.
- Streams are saved in checkpoints and snapshots by name.
- A subsystem draws random numbers only from its own stream, and always in a fixed order (sorted by agent ID or by row-major tile index).

### 3.3 Configuration

- Nested dataclasses in `config.py`, all with defaults and `validate()` checks (bounds, finiteness, consistency).
- Config can be loaded from a TOML file and overridden from the CLI. Overrides use dotted paths such as `vegetation.flora_spread_probability`.
- The experiment framework’s `ConfigOverride` allow-list must be extended whenever a new runtime-tunable parameter is added.

### 3.4 Feature flags and ablation

Every new mechanism has `enabled: bool = False` in its config dataclass. When disabled, the mechanism is a no-op and consumes no random numbers, so older golden tests stay valid. This also makes ablation experiments trivial: same seed, flag on versus off.

### 3.5 Metrics first

Before implementing a mechanism, register the metrics that will show whether it works (via `MetricRegistry`). A feature without a metric is not accepted.

### 3.6 Testing pyramid

| Layer | Purpose | Tools and markers |
| --- | --- | --- |
| Unit | Pure functions and small classes | `pytest` |
| Property-based | Invariants over random inputs (energy conservation, bounds, no overlapping agents) | `hypothesis` (new dev dependency) |
| Determinism and golden | Same seed gives same state digest; snapshot round trip | `tests/golden/`, helper `state_digest()` |
| Simulation invariants | Population never negative, no two agents on one tile, food within `[0, capacity]`, IDs unique | run 500 to 2,000 ticks on small worlds |
| Behaviour | Agents do what they should (move toward food, remember patches) | scripted tiny worlds |
| Statistical | Effects hold across seeds (for example memory improves lifespan) | marker `@pytest.mark.stat`, 10 or more seeds, uses Mann-Whitney U |
| Performance | Tick time within budget | marker `@pytest.mark.perf`, run locally and nightly |
| Integration | API, worker, WebSocket, persistence | Phase H |
| End to end | Browser flow | Playwright, Phase H |

Markers are registered in `pyproject.toml`. Default `pytest` skips `slow`, `stat` and `perf`; CI runs `slow` and `stat` on a nightly schedule.

### 3.7 Performance rules

- Profile first (`cProfile`, `py-spy`, or `scalene`). Do not guess.
- No allocation of lists, dicts or objects per tile per tick in hot loops.
- Prefer NumPy array operations over Python loops over tiles.
- Keep sim-affecting arithmetic deterministic: elementwise NumPy operations are fine; avoid reductions (sum, mean) whose result feeds back into the simulation, because summation order can differ.
- Keep a log of every optimization with before and after numbers in `docs/benchmarks.md`.

### 3.8 Documentation and ADRs

Create `docs/` with: `architecture.md`, `simulation-lifecycle.md`, `testing-strategy.md`, `benchmarks.md`, `known-limitations.md`, `results/`, `adr/`.

ADR template (`docs/adr/NNN-title.md`): **Context**, **Problem**, **Options considered**, **Decision**, **Consequences**, **Status**.

### 3.9 Behaviour change policy

If a task unavoidably changes simulation output (for example a new RNG registry), the task must: (1) have an ADR, (2) regenerate golden files in a dedicated commit, (3) note the change in the changelog, and (4) re-run the key experiments to confirm results are qualitatively unchanged.

---

## 4. Calendar

Sprint 1 starts Monday 21 December 2026. Each sprint is two weeks and about 25 hours. Suggested weekly rhythm: two build sessions, one test and documentation session, and one short experiment review.

| Sprint | Dates | Phase | Main deliverables |
| --- | --- | --- | --- |
| 1 | 21 Dec to 3 Jan | A | Audit, RNG registry, golden tests, CI |
| 2 | 4 to 17 Jan | A, Track X | Snapshots to disk, event log, headless CLI, metrics to disk |
| 3 | 18 to 31 Jan | B | Benchmark harness, profile, world field arrays |
| 4 | 1 to 14 Feb | B | Occupancy grid, fast perception, fast reproduction, big worlds |
| 5 | 15 to 28 Feb | B, Track X | Process-separated viewer, render optimization, parallel experiment runner |
| 6 | 1 to 14 Mar | C | Flora lifecycle, seasons, climate events |
| 7 | 15 to 28 Mar | C, Track X | Terrain cost, agent memory, nutrition variety, stats tooling |
| 8 | 29 Mar to 11 Apr | D | Trait registry, trade-offs, lineage analytics, selection experiments |
| 9 | 12 to 25 Apr | E | Relationships, kin, sharing, reputation |
| 10 | 26 Apr to 9 May | F | Culture, tags, group detection |
| 11 | 10 to 23 May | G, H | Belief and ritual (lite), interface layer for the web |
| 12 | 24 May to 6 Jun | H | FastAPI, worker, persistence, WebSocket protocol |
| 13 | 7 to 20 Jun | H | Next.js and PixiJS frontend, analytics pages |
| 14 | 21 Jun to 4 Jul | H, I | Deployment, demo mode, ablation report, README |
| Buffer | 5 to 18 Jul | I | Bug bash, benchmarks table, demo rehearsal, release tag |

Appendix N holds the hour-based Plan B, which overrides these sprint assignments where they differ. If you fall behind: cut Stretch tasks (neuroevolution brains, thirst, extra experiments), then Should tasks in Phases E to G. Phases A, B, the web MVP and the documentation are not cut.

---

## 5. Phase A: Foundation hardening (Sprints 1 and 2)

**Objective.** Make the existing engine trustworthy, reproducible, saveable and automatically tested before changing anything big.

### A-01 Baseline audit (Must)

- **Goal.** Establish ground truth.
- **Files.** Create `docs/baseline.md`; edit `README.md`, `docs/known-limitations.md`.
- **Details.** Run `pytest -q --durations=15` and record count, runtime and slowest tests. Read the source for each claim in the README and correct or delete those that disagree. Resolve K-07 by reading `main.py` and the timeline module. List every module with its line count and test count.
- **Tests.** None new. The suite must remain at 176 passing.
- **Done when.** `docs/baseline.md` exists and the README makes no unverified claim.

### A-02 RNG stream registry and update-order fairness (Must)

- **Goal.** Replace seed offsets with named streams, and make agent update order explicit and fair.
- **Files.** Create `src/eidolon/core/rng.py`; edit `core/simulation.py`, `experiments/checkpoint.py`, `docs/adr/001-rng-streams.md`.
- **Details.** Implement `RngStreams` as in 3.2. Migrate the five existing streams. Add an `ORDER` stream and shuffle the agent processing order each tick (sorted by ID first, then shuffled with the `ORDER` stream) unless the current code already does this; if it does, document it and still route it through the registry. Update `Checkpoint` to store stream states by name. Because this changes outputs, follow the behaviour change policy in 3.9.
- **Tests.** Streams with different names are independent; adding a new stream name does not change values from existing streams; same seed gives same first 100 values; checkpoint round trip restores all streams; processing order is a permutation of alive agent IDs and is reproducible.
- **Done when.** All tests pass, ADR-001 written, goldens regenerated (after A-03).

### A-03 Golden determinism tests and state digest (Must)

- **Goal.** Detect any accidental behaviour change.
- **Files.** Create `src/eidolon/core/digest.py`, `tests/golden/test_determinism.py`, `tests/golden/expected_digests.json`.
- **Details.** `state_digest(sim) -> str` returns a SHA-256 over a canonical serialization: tick, every tile’s food and flora in row-major order, every agent sorted by ID with all fields (floats via `float.hex()`), and all RNG states. Golden tests run 500 ticks for seeds 1, 2 and 3 on a 32 by 32 world and compare digests to stored values. Include a script `scripts/regen_goldens.py` that rewrites the file; it requires `--confirm`.
- **Tests.** Two independent runs equal; run to 500 equals run to 250 then continue to 500 from a checkpoint; different seeds differ.
- **Done when.** Digests stable on repeated runs.

### A-04 Snapshots to disk (Must)

- **Goal.** Save and load a complete simulation to a file.
- **Files.** Create `src/eidolon/persistence/snapshot.py`, `tests/persistence/test_snapshot.py`.
- **Details.** Format: gzip-compressed JSON with `schema_version`, `config` (full dataclass dict), `tick`, `world` (layers as lists now, NumPy `.npz` in Phase B), `agents`, `rng_states`, `event_log_cursor`. API: `save_snapshot(sim, path)`, `load_snapshot(path) -> Simulation`. Reject unknown schema versions with a clear error. Do not use `pickle`.
- **Tests.** Round trip gives identical `state_digest`; continuing a loaded sim matches an uninterrupted run; corrupt file raises a clear error; older schema version is rejected.
- **Done when.** Snapshot of a 2,000-tick run loads and continues identically.

### A-05 Event log (Must)

- **Goal.** A typed history of what happened, for the timeline, analytics and replay.
- **Files.** Create `src/eidolon/core/events.py`, `tests/simulation/test_events.py`.
- **Details.** `Event` dataclass: `tick`, `kind` (enum: BIRTH, DEATH, STARVATION, CONCEPTION\_ATTEMPT, FLORA\_SPREAD\_BATCH, and later kinds), `agent_ids`, `position`, `data` (small dict). `EventLog` is a ring buffer (default 50,000 events) with an optional sink writing JSON lines to disk. Aggregate high-volume events (flora spread) into per-tick counts instead of one event each. Population lifecycle counters read from the log.
- **Tests.** Every birth and death produces exactly one event; ring buffer drops the oldest; sink output parses; event order is by tick.
- **Done when.** Counts in the log match `population_lifecycle` counters across a 2,000-tick run.

### A-06 Metrics to disk and headless CLI (Must)

- **Goal.** Run experiments and simulations without the UI and keep the results.
- **Files.** Create `src/eidolon/run.py` (so `python -m eidolon.run` works), `src/eidolon/experiments/storage.py`.
- **Details.** CLI: `python -m eidolon.run --seed 1 --ticks 5000 --config configs/default.toml --out results/run1 --sample-every 10 --override vegetation.flora_spread_probability=0.02`. Output folder holds `config.json`, `metrics.csv`, `events.jsonl`, `final_snapshot.json.gz`, `summary.json`. Extend `RunResult` with `save(dir)` and `load(dir)`.
- **Tests.** CLI end-to-end on a tiny world; output files exist and parse; same invocation twice gives identical `metrics.csv`.
- **Done when.** One command reproduces a run and its files.

### A-07 Continuous integration (Must)

- **Goal.** Every push is tested on Windows and Linux.
- **Files.** `.github/workflows/ci.yml`, `pyproject.toml` (dev extras).
- **Details.** Matrix: Ubuntu and Windows, Python 3.11 and 3.12. Steps: install with `pip install -e .[dev]`, `ruff check`, `pytest --cov=src/eidolon --cov-report=term-missing -m "not slow and not stat and not perf"`. Add dev dependencies `pytest-cov`, `hypothesis`, `ruff`. If `noise==1.2.2` fails to build on Linux, record it in an ADR and choose: pin a wheel, vendor a small Perlin implementation, or switch to `opensimplex`. Any switch changes terrain and requires 3.9.
- **Done when.** CI is green on both operating systems.

### A-08 Lint and type configuration (Should)

- Configure `ruff` rules (`E`, `F`, `I`, `B`, `UP`) and gradual `mypy` (strict only for `core/`, `agents/` and `persistence/` at first). Fix findings in small commits. No behaviour changes.

### A-09 Remove placeholders (Must)

- Decide for `ai/utility.py` and `world/layers.py`: either delete, or fill (the utility file becomes the home for shared scoring helpers in Phase C, and `layers.py` is superseded by `world/fields.py` in Phase B). Prefer deleting both now and creating real files when needed.

### A-10 Documentation skeleton (Must)

- Create `docs/` as in 3.8, `CHANGELOG.md` (Keep a Changelog format), ADR-001 from A-02, and a one-page `docs/architecture.md` with a layered diagram.

### Phase A gate

- [ ] CI green on Windows and Linux.
- [ ] Golden determinism tests pass; snapshot round trip passes.
- [ ] `python -m eidolon.run` reproduces a run from one command.
- [ ] README corrected; `docs/baseline.md` written.
- [ ] Tag `phase-A-done`.

---

## 6. Phase B: Scale and smoothness (Sprints 3 to 5)

**Objective.** Run thousands of agents smoothly. This is the most important engineering phase for the project’s credibility. Work in the order given; do not optimize anything before B-01 and B-02.

### B-01 Benchmark harness (Must)

- **Goal.** Reproducible performance numbers.
- **Files.** Create `benchmarks/bench_sim.py`, `benchmarks/scenarios.py`, `benchmarks/baseline.json`, `docs/benchmarks.md`.
- **Details.** A scenario builder creates a world of size W by H and places exactly N agents deterministically (new config field `PopulationConfig.initial_agent_count: int | None = None`; when set it overrides the spawn probability; default `None` preserves behaviour). Grid of cases: (N, W by H) in {(200, 56), (1000, 128), (5000, 256), (10000, 384)}. For each case run 300 warm-up ticks, then 500 measured ticks. Record ticks per second, milliseconds per tick for each subsystem (add optional timers to `Simulation.step()` behind `profile=True`), peak memory (`tracemalloc` or `psutil`), and agent count at the end. Output JSON and a markdown table.
- **Tests.** Harness runs a tiny case in under 5 seconds and outputs valid JSON.
- **Done when.** Baseline numbers for all cases are committed in `docs/benchmarks.md`. If the larger worlds cannot be generated quickly, note the generation time too.

### B-02 Profile and decide (Must)

- **Goal.** Find real bottlenecks.
- **Details.** Profile the 1,000 agent case with `cProfile` and `py-spy`. Produce a table of subsystem share of tick time. Expected suspects: `FoodSystem.grow` and `spread` iterating all tiles in Python, the per-tick occupancy index rebuild, `find_visible_food` scanning a square of `Tile` objects per agent, all-pairs or neighbour scanning in reproduction, mortality rolls, and the renderer. Write ADR-002 listing the top three by share and the planned fix order. Rule: fix the largest share first.
- **Done when.** ADR-002 committed with the profile table.

### B-03 World field arrays (Must)

- **Goal.** Store world layers as NumPy arrays instead of per-tile objects.
- **Files.** Create `src/eidolon/world/fields.py`; edit `world/world.py`, `world/tile.py`, `core/food_system.py`, `generation/*`.
- **Details.** `WorldFields` holds 2D arrays indexed `[y, x]`: `food` (float64), `capacity` (float64), `growth_rate` (float64), `flora_type` (int8, with -1 for none), `decoration_type` (int8), `biome` (int8), `elevation`, `temperature`, `moisture` (float32). Migration in two steps so tests keep passing: (1) arrays become the source of truth and `Tile` becomes a thin read-write view delegating to the arrays; (2) `FoodSystem.grow` is vectorized. Check the current growth formula in `food_system.py` and reproduce it exactly with array operations (for example `np.minimum(capacity, food + rate * dt)`). Flora spreading: gather source tiles with `np.argwhere`, process in row-major order and draw random numbers in the same order as before so results are unchanged; if vectorizing the spread forces a different draw order, apply policy 3.9.
- **Tests.** Property test: arrays and `Tile` views always agree; vectorized growth matches the old loop on random worlds (use a stored copy of the old function in the test as the oracle); food stays within `[0, capacity]`; goldens unchanged.
- **Done when.** Growth of a 256 by 256 world takes well under 5 ms per tick.

### B-04 Occupancy grid (Must)

- **Goal.** Replace the per-tick occupancy rebuild with a persistent array.
- **Files.** Create `src/eidolon/world/occupancy.py`; edit `core/simulation.py`, `agents/reproduction.py`.
- **Details.** `OccupancyGrid` is an `int32` array of agent IDs with `-1` for empty. Updated incrementally on move, birth and death. Provide `is_free(x, y)`, `occupant(x, y)`, `neighbors(x, y, radius)` returning IDs in deterministic row-major order. Keep the hard one-agent-per-tile rule.
- **Tests.** Property test: after random moves, births and deaths the grid matches a freshly rebuilt index; no tile ever holds two agents; goldens unchanged.

### B-05 Fast perception (Must)

- **Goal.** Vectorize the food scan.
- **Details.** `find_visible_food` slices `food[y0:y1, x0:x1]` clipped to world bounds, masks tiles with food above a threshold and not blocked, and returns candidates. `choose_food_target` computes the existing utility score (food weight times amount, minus travel cost weight times distance, scaled by the hunger factor) with array operations. Ties are broken by smaller distance, then smaller row, then smaller column, exactly matching the old behaviour; read the old code to confirm.
- **Tests.** Equivalence test against the old scalar implementation on 1,000 random situations; edge cases at world borders; vision radius 0.

### B-06 Agent storage decision (Must decision, Should implementation)

- **Goal.** Decide whether per-agent Python overhead is now the bottleneck.
- **Details.** After B-03 to B-05, re-run the benchmark. If the 5,000 agent case meets the target, keep agent objects and write ADR-003 recording that decision. If not, implement a struct-of-arrays `AgentStore` (NumPy columns for ID, x, y, energy, hunger, age, sex, trait values, alive flag, last birth tick) with `Agent` becoming a lightweight view, migrating one subsystem at a time (needs update first, since it is a pure vector operation). Mortality and needs updates become vectorized; random rolls are drawn as one array per tick from the relevant stream in agent ID order.
- **Tests.** Digest equality with the object version where possible; otherwise statistical equivalence over 20 seeds plus ADR approval.

### B-07 Fast reproduction discovery (Must)

- **Details.** Use the occupancy grid to find adjacent opposite-sex pairs: for each eligible agent in ID order, check its 8 neighbours via the grid; avoid duplicate pairs. Keep the existing probability formula.
- **Tests.** Same pairs as the old implementation on random layouts; no agent in two pairs per pass.

### B-08 Large worlds and population by count (Must)

- **Details.** Support world sizes up to 512 by 512. Speed up generation: if `noise.pnoise2` is too slow, generate Perlin layers with NumPy (vectorized gradient noise) or cache generated worlds to disk keyed by the hash of seed and terrain config (`.npz`). Add `PopulationConfig.initial_agent_count`. Rescale defaults for large worlds in `configs/large.toml` (for example food capacity, perception), keeping `default.toml` unchanged.
- **Tests.** World generation deterministic and cached copy equals fresh generation; placement of N agents never collides; time budget test on 256 by 256 generation.

### B-09 Separate simulation from viewer (Must)

- **Goal.** The viewer must never wait for the simulation.
- **Files.** Create `src/eidolon/interface/snapshot_view.py`, `src/eidolon/interface/sim_process.py`; edit `main.py`, `rendering/*`.
- **Details.** The simulation runs in a `multiprocessing.Process`. Every N ticks (or at most 30 times per second of wall time) it writes a compact `SnapshotView` into a double-buffered `multiprocessing.shared_memory` block: agent arrays (`id`, `x`, `y`, `sex`, `flags`, `energy`), the tick, and a dirty list of food changes (or a food layer copy every 10 snapshots). The viewer reads the front buffer and never touches engine objects. Control messages (pause, resume, set speed, step, seek, select agent) go through a `multiprocessing.Queue`. Agent inspection requests return a detailed dict through a response queue. Keep the old in-process mode behind `--inprocess` for debugging. Define `SnapshotView` as a plain data class: the same structure will be used by the web protocol in Phase H.
- **Tests.** Process starts, advances ticks, pauses, resumes and stops cleanly; snapshot content matches engine state at that tick; the viewer survives the simulation process exiting; no zombie processes.

### B-10 Rendering optimization (Must)

- **Details.** Cache the static terrain as one pre-rendered surface per zoom level and invalidate only the tiles whose flora or food state changed (chunked dirty rectangles, for example 16 by 16 tiles). Cull everything outside the camera. At low zoom draw agents as 1 to 3 pixel rectangles, at medium zoom as small shapes, and at high zoom as full glyphs. Compute overlays (food, temperature, moisture) from arrays with `pygame.surfarray` or by colour-mapping once per change. Show an FPS and ticks-per-second counter. Target 60 FPS with 5,000 agents.
- **Tests.** Culling test (nothing drawn outside the camera), LOD selection test, chunk invalidation test, frame time budget test using a headless pygame surface (`SDL_VIDEODRIVER=dummy`).

### B-11 Performance regression gate (Should)

- **Details.** `pytest -m perf` runs three cases from `benchmarks/baseline.json` and fails if any is more than 20 percent slower. Because CI machines are noisy, run it locally before merging performance-sensitive tasks and nightly in CI as non-blocking.

### B-12 Scaling curve (Must)

- **Details.** Generate a plot of ticks per second against agent count (200 to 10,000) and subsystem time breakdown. Save in `docs/benchmarks.md`. This is a README asset.

### Phase B gate

- [ ] Targets in section 2 met, or an ADR explains each miss and the plan.
- [ ] Viewer is smooth at 5,000 agents.
- [ ] Goldens unchanged, or regenerated under 3.9 with ADRs.
- [ ] Benchmarks and scaling plot committed.
- [ ] Tag `phase-B-done`.

---

## 7. Track X: Experiment framework growth (runs alongside Phases A to I)

**Objective.** Turn the existing framework (`Scenario`, `Checkpoint`, `MetricRegistry`, `ExperimentRunner`, `compare_results`, `analyze_results`) into a research instrument that can run large, parallel, statistically sound studies and produce reports automatically. Existing definitions live in `experiments/definitions/`; keep that layout.

### X-01 Results on disk (Must, Sprint 2)

Covered by A-06. Every run writes `config.json`, `metrics.csv`, `events.jsonl`, `summary.json`. Add a `manifest.json` per experiment folder listing all runs, seeds, overrides, git commit hash, Python version and package versions. Runs record the commit hash so results are traceable.

### X-02 Parallel runner (Must, Sprint 5)

- **Files.** `src/eidolon/experiments/parallel.py`, `tests/experiments/test_parallel.py`.
- **Details.** `ExperimentRunner.run_parallel(specs, workers=N)` uses `concurrent.futures.ProcessPoolExecutor`. Each run builds its own `Simulation` inside the worker process from a picklable `RunSpec` (config dict, seed, overrides, tick count). Results are returned in spec order regardless of completion order. A failing run becomes `RunResult.failed` with the traceback text and does not stop the others. Support `--workers auto` (CPU count minus one) and a progress bar (plain text, no new dependency).
- **Tests.** Parallel results equal serial results exactly; failure isolation; ordering; cancellation via KeyboardInterrupt leaves no orphan processes.

### X-03 Sweeps and replicates (Must, Sprint 7)

- **Details.** `SweepSpec` expands a grid of parameter values (dotted config paths) times a list of replicate seeds (default 20). Replicate seeds derive from a base seed deterministically (`base + 1000 * i`). Each point stores all replicate results. Add `compare_groups(a, b, metric)` which returns means, standard deviations, a bootstrap 95 percent confidence interval of the mean difference, effect size (Cohen’s d or Cliff’s delta), and a Mann-Whitney U p-value. Add `scipy` as an **analysis extra** (`pip install -e .[analysis]`), not a core dependency.
- **Tests.** Known synthetic distributions give expected p-values and intervals; grid expansion count; reproducible replicate seeds.

### X-04 Plots and reports (Must, Sprint 7)

- **Details.** `reporting.py` gains `plot_timeseries(results, metric, band="ci")` (mean line with a confidence band across replicates), `plot_sweep(results, param, metric)`, `plot_distribution(results, metric)` (box and strip plot), and `write_report(experiment_dir)` that creates `report.md` with hypothesis, configuration table, plots, statistical comparison tables and the exact reproduction command. Use `matplotlib` (analysis extra). Headless backend (`Agg`).
- **Tests.** Plot functions create non-empty PNG files from small synthetic results; report contains all required sections.

### X-05 Ablation suite (Must, Sprint 14)

- **Details.** `experiments/ablation.py` defines `AblationSet(base_config, flags)` where each flag disables one mechanism (`seasons`, `memory`, `sharing`, `reputation`, `tags`, `social_learning`, `ritual_trust`, `punishment`). It runs full-on versus each single-off with the same seeds. Output is a table: metric, full model, each ablation, effect size, p-value.
- **Tests.** Disabled flags are really no-ops (digest equals a run with the feature code path skipped); report table has one row per flag.

### X-06 Experiment catalog (Must, continuous)

- Every experiment is a file in `experiments/definitions/` with a docstring giving: **hypothesis**, **prediction** (direction and rough size), **config overrides**, **metrics**, **seeds**, **runtime estimate**. Appendix B lists the planned catalog. `python experiments/run.py --list` prints name, phase and hypothesis. `python experiments/run.py <name> --workers auto --out results/<name>` runs it.
- A nightly CI job runs the **smoke** variant of each experiment (1 seed, 200 ticks) to ensure none rot.

### X-07 Experiment determinism and provenance (Must)

- A result folder is valid only if re-running its manifest on the same commit reproduces `metrics.csv` byte for byte. Add a `python experiments/verify.py <dir>` command and a test that runs it on a tiny experiment.

### Track X gate (checked at the end of Phase I)

- [ ] Parallel runner and sweeps with replicates work and are tested.
- [ ] Reports generate automatically.
- [ ] At least 30 catalogued experiments, each with a stored result.
- [ ] `verify.py` passes on all stored results.

---

## 8. Phase C: Living, changing ecology (Sprints 6 and 7)

**Objective.** Create pressure and variety so that adaptation, memory and cooperation have something to solve. At the end the world should show boom and bust, not a flat equilibrium. Every mechanism below is behind its own `enabled` flag.

### C-01 Flora lifecycle and death (Must)

- **Goal.** Plants die, so space is freed and spreading continues.
- **Files.** `core/food_system.py` (or new `core/flora_lifecycle.py`), `config.py` (`FloraLifecycleConfig`), RNG stream `FLORA_DEATH`.
- **Details.** Each tick, for each flora tile compute death probability `p = base_death_probability * (1 + unsuitability_multiplier * (1 - suitability))`, where `suitability = get_flora_suitability(...)` for the tile’s current effective climate. Defaults: `base_death_probability = 0.0002`, `unsuitability_multiplier = 5.0`. On death, the tile loses flora and any food above a small residue, and becomes eligible for spreading. Vectorize: draw one random array per tick in row-major order of flora tiles. Emit an aggregated per-tick event count.
- **Tests.** Probability formula; tiles with zero suitability die faster; death never creates negative food; with spread and death both on, flora count stays within plus or minus 30 percent of its start over 5,000 ticks on default biomes (stat test); disabled flag gives identical digests to before.
- **Metrics.** `flora_count`, `flora_deaths_per_tick`, `flora_births_per_tick`, `bare_land_fraction`.

### C-02 Seasons (Must)

- **Goal.** Time-varying temperature and moisture.
- **Files.** `src/eidolon/world/climate.py`, `SeasonConfig` with `enabled=False`, `year_length_ticks=400`, `temperature_amplitude=0.15`, `moisture_amplitude=0.10`, `growth_modulation=0.5`.
- **Details.** Base layers stay immutable. Each tick compute effective layers: `temperature_eff = clip(temperature + A_t * sin(2 pi (t / year + phase_y)), 0, 1)` and similarly for moisture with a quarter-year offset. The phase offset can depend on latitude (y coordinate) so hemispheres differ. Food growth rate is multiplied by a seasonal factor derived from the flora’s suitability under the effective climate, so growth peaks in the favourable season. Recompute the effective climate arrays once per tick (vectorized), not per tile in Python.
- **Tests.** Period equals `year_length_ticks`; effective values stay in `[0, 1]`; growth rate peaks in the favourable season; flag off gives the old digests; seasons are deterministic.
- **Metrics.** `season_phase`, `mean_effective_temperature`, `total_food` (expect an oscillation with the year).

### C-03 Climate events: droughts and bountiful years (Should)

- **Details.** A seeded scheduler (stream `CLIMATE`) creates regional events: a drought is a circle (radius 8 to 25 tiles) where moisture is reduced by 0.2 to 0.4 for 50 to 200 ticks, with a smooth falloff at the edge. Average one event per 3 to 6 years. Optionally the inverse (a rainy period). Events are stored in a list with start tick, end tick, centre, radius and strength so they can be shown in the UI and logged as events (`DROUGHT_START`, `DROUGHT_END`).
- **Tests.** Schedule is reproducible; moisture returns to baseline after the event; event area stays inside bounds; two overlapping events combine and still clip to `[0, 1]`.
- **Metrics.** `active_events`, `food_in_event_area`, `population_displacement`.

### C-04 Terrain movement cost (Must)

- **Details.** Entering a tile costs extra energy: `move_cost = base_move_cost * (1 + slope_weight * abs(elevation_to - elevation_from)) * biome_multiplier[biome_to]`. Defaults: `base_move_cost = 0.1`, `slope_weight = 4.0`, biome multipliers: GRASS 1.0, FOREST 1.3, DESERT 1.2, TUNDRA 1.4, WATER impassable. The decision utility subtracts the **path cost estimate** (straight-line sum, not full pathfinding) instead of plain distance. Keep it vectorized: precompute a cost layer `terrain_cost[y, x]` once, and recompute only if elevation or biome changes.
- **Tests.** Uphill costs more than flat; cost layer matches formula; agents prefer a slightly smaller food patch on flat ground over a larger one across a steep hill when the weights say so; flag off equals old behaviour.

### C-05 Spatial memory of food (Must)

- **Goal.** Agents remember where food was, so they stop wandering blindly.
- **Files.** `src/eidolon/agents/memory.py`, `ai/decision.py`, `config.py` (`MemoryConfig`).
- **Details.** Each agent has a bounded list of `FoodMemory(x, y, amount_seen, tick_seen)` (default capacity 8). When the agent sees a food tile above `memory_threshold`, it records or updates the entry for that tile (merge entries within 2 tiles; evict the lowest `confidence` when full). `confidence = amount_seen / capacity_seen * exp(-(tick - tick_seen) / memory_half_life)`, half life 300 ticks. When no food is visible and hunger is above `memory_seek_hunger` (default 30), the agent moves toward the best remembered patch scored as `confidence * food_weight - travel_cost_weight * path_cost`. When it arrives and finds the food gone, the entry is deleted. Memory capacity becomes a heritable trait in Phase D (`memory_capacity`, with an energy cost per slot per tick).
- **Tests.** Insertion, merging, eviction order, decay; agent with a memory heads to the remembered tile; stale memory is deleted on arrival; no memory means old behaviour; memory contents are included in snapshots; memory size bounded under property tests.
- **Stat test (marker `stat`).** Over 20 seeds with seasons on, mean lifespan with memory is higher than without (Mann-Whitney p below 0.05). If the test fails, the mechanism is not useful yet: tune before moving on.

### C-06 Food quality variety (Should)

- **Details.** Each flora type gets `energy_per_food` and `capacity_multiplier` (config table; for example TREE higher capacity and lower energy, MUSHROOM low capacity and high energy, CACTUS in deserts only). Eating converts food units to energy using the tile’s flora type. The decision score uses expected energy, not raw food units. Agent feeding efficiency still applies on top.
- **Tests.** Energy gain equals food times `energy_per_food` times efficiency; the utility prefers higher-energy patches at equal distance.

### C-07 Thirst and water (Stretch)

- **Details.** Add a `thirst` need rising each tick, reset by standing within 1 tile of WATER. Agents must balance food and water locations, which creates geography (rivers and coasts become valuable). Death by dehydration after a long threshold. Only attempt after everything else in this phase is complete, because it changes balance everywhere.

### C-08 Ecology experiments and calibration (Must)

- Run experiments E-C1 to E-C6 (Appendix B). Calibrate defaults in `configs/ecology.toml` so that, across 20 seeds on a 128 by 128 world with 1,000 starting agents, population neither explodes nor collapses within 20,000 ticks in at least 80 percent of runs, while droughts cause visible dips (peak-to-trough drop of 20 percent or more).

### Phase C gate

- [ ] Seasons, flora death and climate events work, are tested, and are off by default.
- [ ] With the ecology config, boom and bust appears in at least 80 percent of 20 seeds without extinction.
- [ ] Memory stat test passes.
- [ ] ADRs written for the seasonal model and memory design.
- [ ] Tag `phase-C-done`.

---

## 9. Phase D: Evolution you can prove (Sprint 8)

**Objective.** Show that selection actually acts on heritable traits. This phase makes the evolutionary claims defensible, and prepares the genome for social and cultural traits.

### D-01 Trait registry (Must)

- **Goal.** Adding a trait should take one declaration, not edits in five files.
- **Files.** `src/eidolon/agents/traits.py`, edits to `phenotype.py`, `phenotype_factory.py`, `inheritance.py`, `mutation.py`.
- **Details.** `TraitSpec(name, minimum, maximum, integer, initial_mean, initial_std, mutation_probability, mutation_sigma_fraction)`. A `TRAITS` tuple lists all specs. `Phenotype` stores values in a fixed-order tuple (or NumPy array) indexed by trait; named accessors remain for readability (`phenotype.vision_radius`). Inheritance and mutation loop over specs. Keep the existing three traits (vision radius, metabolic rate, feeding efficiency) with identical behaviour; existing tests must pass without edits besides imports. The inspector and metrics enumerate traits from the registry.
- **Tests.** Midpoint inheritance and stochastic rounding for integer traits are unchanged for old traits; bounds always respected after mutation (property test); adding a dummy trait in a test fixture flows through factory, inheritance, mutation, metrics and the inspector.

### D-02 Make every trait cost something (Must)

- **Details.** Define in config explicit trade-offs, documented in `docs/traits.md`:
  - Vision radius: upkeep `vision_cost_per_tile * radius` energy per tick (default 0.01 per tile).
  - Metabolic rate: faster metabolism increases energy decay and also increases reproduction speed (shorter cooldown scaled by rate) so it is not strictly bad.
  - Feeding efficiency: higher efficiency increases hunger growth rate (a hungrier agent) or adds an upkeep cost `efficiency_upkeep` per tick, so it is not strictly good.
  - Memory capacity (added in D-03): upkeep per slot.
- **Tests.** For each trait, a scripted scenario shows both a benefit and a cost; no trait setting dominates all others over a fitness proxy computed on a small grid of trait values (a regression test that guards against “free” traits).

### D-03 New traits (Should)

- Add through the registry: `memory_capacity` (integer 0 to 16), `fertility` (scales conception probability, costs more energy per birth), `lifespan_factor` (scales old-age onset, with a reproduction maturity trade-off), `boldness` (willingness to travel farther for food, with a higher mortality risk in hazards, once hazards exist). Social traits `generosity`, `sociability` arrive in Phase E; cultural traits are not genes (Phase F).

### D-04 Lineage store and analytics (Must)

- **Files.** `src/eidolon/analysis/lineage.py`.
- **Details.** Build from the event log or agent identities: parent links, generation, birth and death ticks, offspring count. Provide: `descendants(agent_id)`, `lineage_depth`, `founder_survival(tick)` (fraction of founder lines with living descendants), `effective_population_size` estimate (harmonic mean over time), `genetic_diversity(tick)` (mean pairwise trait distance on a sample of 500 agents), `heritability(trait)` (slope of parent-offspring regression on midparent value), `selection_gradient(trait)` (regression of relative lifetime offspring count on standardized trait value).
- **Tests.** Synthetic lineages with known answers (a hand-built tree, a trait perfectly inherited gives heritability 1, a purely random trait gives about 0); performance bounded to O(N log N) for N of 10,000 records.

### D-05 Selection experiments (Must)

Run E-D1 to E-D6 (Appendix B). Each states its prediction **before** being run, stored in the experiment docstring and in git history.

1. **Vision under scarcity.** With vision cost on, high food scarcity should select for either larger or smaller vision depending on patchiness; predict and verify the direction in at least two food regimes.
2. **Neutral control.** Disable the fitness effect (random culling of parents regardless of traits) and confirm trait means only drift.
3. **Mutation sweep.** Diversity rises with mutation rate; adaptation speed peaks at intermediate rates.
4. **Carrying capacity.** Halving food capacity roughly halves equilibrium population (within plus or minus 25 percent).
5. **Founder effect.** Small founding populations show larger divergence between replicates than large founding populations.
6. **Trade-off frontier.** The surviving trait combinations lie near a frontier, not at a corner of the allowed ranges.

### D-06 Optional: neuroevolution brains (Stretch, decision point at the start of Sprint 8)

- **Goal.** Meaningful ML content: inherited neural policies compared with the hand-written utility policy.
- **Details.** A tiny MLP (inputs: local food gradient in 8 directions, hunger, energy, nearest-agent direction; one hidden layer of 8 units; outputs: 9 move scores) whose weights are the genome (about 150 floats). Inheritance by uniform crossover, mutation by Gaussian noise. Inference batched over all agents with NumPy (`einsum` or `matmul`) so it scales. Compare against the utility brain over 20 seeds on survival and population. Keep the utility policy as the default and as the control. Do this only if Phases A to C finished on time.
- **Tests.** Batched inference equals per-agent inference; weights bounded; inheritance is reproducible.

### Phase D gate

- [ ] Trait registry in place, all traits costed, documented.
- [ ] At least three selection experiments show the predicted direction with confidence intervals and p-values.
- [ ] Neutral control shows drift only.
- [ ] Lineage analytics tested against synthetic ground truth.
- [ ] Tag `phase-D-done`.

---

## 10. Phase E: Social foundations (Sprint 9)

**Objective.** Let agents recognize, remember and help each other, with real costs and real cheaters, so cooperation is something that has to evolve rather than something that is built in.

### E-01 Neighbour queries (Must)

- **Details.** `systems/social/neighbors.py`: `agents_within(agent_id, radius)` using the occupancy grid (Chebyshev radius) returning sorted IDs. For radius above 3, use a coarse bucket grid (cell size 8) for speed. Never compare all pairs.
- **Tests.** Equals brute force on random layouts; sorted output; respects world bounds.

### E-02 Relationship store (Must)

- **Files.** `systems/social/relationships.py`, `SocialConfig` (`enabled=False`).
- **Details.** Per agent: bounded dictionary `other_id -> Relation(affinity: float, last_tick: int, interactions: int)`, capacity 16. Affinity range `[-1, 1]`. **Lazy decay**: when read, apply `affinity *= exp(-(tick - last_tick) / affinity_half_life)` (half life 400 ticks), so no per-tick loop is needed. Eviction removes the entry with the smallest `abs(affinity) * recency`. Dead agents’ entries are pruned lazily on access.
- **Tests.** Decay math; capacity bound; eviction order; pruning; serialization in snapshots; memory use per agent bounded (property test).

### E-03 Kin recognition (Must)

- **Details.** From `AgentIdentity.parent_ids` compute `kin_coefficient(a, b)`: parent or child 0.5, full sibling 0.5, half sibling 0.25, grandparent or grandchild 0.25, otherwise 0. Cache by sorted ID pair in a bounded LRU. Agents recognise kin only when within vision range (kin recognition is a config switch to allow experiments with and without it).
- **Tests.** Coefficients on a hand-built family; symmetric; cache bound.

### E-04 Interaction system and sharing (Must)

- **Files.** `systems/social/interaction.py`, genome traits `generosity` (0 to 1) and `sociability` (0 to 1) registered in the trait registry.
- **Details.** Once per tick, in shuffled agent order, an agent with at least one neighbour within `interaction_radius` (default 2) picks the neighbour with the highest need (hunger) and considers **sharing**. It shares `share_amount` (default 5 energy) when `generosity * (kin_coefficient * 1.0 + max(affinity, 0) + base_altruism) * recipient_need_factor > share_threshold`, and only if its own energy stays above `min_reserve` (default 40). Transfer is lossy: the recipient receives `share_amount * transfer_efficiency` (default 0.8), so sharing has a real cost. Outcomes update affinities: recipient’s affinity toward the donor rises by `+0.1`; the donor’s rises by `+0.02`. Record `SHARE` events (aggregated).
- **Tests.** Energy is conserved except for the documented loss; no sharing below the reserve; sharing prefers needy and kin; selfish traits (generosity 0) never share; interactions are order-independent in aggregate but reproducible given a seed.

### E-05 Cheaters and exploitation (Must)

- **Details.** Genome trait `reciprocity` (0 to 1): the probability that a recipient returns a favour when it later meets the donor with surplus energy. Agents with low reciprocity accept help and never return it. Without this trait, any cooperation result is trivial. Donors learn: if an agent that received help from them repeatedly fails to return it, affinity decays faster (a negative adjustment of `-0.05` per ignored opportunity).
- **Tests.** Reciprocal pairs end with positive mutual affinity; exploiters accumulate negative affinity among former donors; no division by zero when no opportunities exist.

### E-06 Reputation and gossip (Should)

- **Details.** Each agent keeps `reputation` entries for other agents in the same bounded relation store (a `reputation` float separate from affinity, range `[-1, 1]`). Agents witnessing a share or a refusal within vision radius update the actor’s reputation in their store. During interactions, partners exchange up to 3 reputation entries about third parties, weighted by trust (`max(affinity, 0)`), discounted by `gossip_discount = 0.5`. Reputation influences who receives help.
- **Tests.** Witness updates; gossip weighting and bounds; no infinite reinforcement (values clipped); gossip does not transmit entries about the receiver itself.

### E-07 Social metrics (Must)

- Register: `mean_relationships_per_agent`, `kin_fraction_of_helped`, `share_events_per_100_ticks`, `reciprocity_rate` (returned favours over opportunities), `mean_affinity`, `clustering_coefficient` (sampled over 500 agents), `assortativity_by_trait` (correlation of a trait between connected agents), `cheater_fraction` (reciprocity below 0.2), `energy_gini` (Gini coefficient of agent energy).
- **Tests.** Each metric on hand-built toy populations with known values.

### E-08 Social experiments (Must)

Run E-E1 to E-E6 (Appendix B): kin selection (Hamilton’s rule: sharing spreads only when kin coefficient times benefit exceeds cost, sweep benefit to cost ratio), reciprocity ablation, cheater invasion over many generations, gossip on or off, scarcity versus cooperation, and a population-density sweep.

### E-09 Inspector and viewer additions (Should)

- Show relationships (top 5 by absolute affinity), reputation, kin links on the selected agent, and a social overlay (lines to strong ties, tinted by affinity).

### Phase E gate

- [ ] Relationship store bounded and tested; performance cost under 25 percent of tick time at 5,000 agents.
- [ ] Sharing is costly and exploitable, and exploiters are measurable.
- [ ] Kin-selection experiment shows sharing correlated with relatedness.
- [ ] Tag `phase-E-done`.

---

## 11. Phase F: Culture, identity and groups (Sprint 10)

**Objective.** Information that spreads by learning, separate from genes, and groups that are **detected from behaviour** rather than assigned. Hard rule: no agent field named `tribe`, `group_id` or `religion` exists in the engine. Groups are analysis results only.

### F-01 Cultural trait vector and tag (Must)

- **Files.** `src/eidolon/agents/culture.py`, `CultureConfig(enabled=False, features=8, values_per_feature=5, tag_range=256, copy_error_rate=0.01)`.
- **Details.** Each agent has `culture: tuple[int, ...]` (length `features`, each in `0..values_per_feature-1`) and `tag: int` (0 to `tag_range - 1`, compared by circular distance). They are **not** in the genome. Founders get random values from the `CULTURE` stream, but clustered by region (initial values sampled from a smooth noise field so that nearby agents start similar; this avoids a trivially random start). At birth, each cultural feature is copied from a randomly chosen parent with probability `1 - copy_error_rate`, otherwise replaced with a random value. The tag copies from a parent and mutates by a small step with probability 0.02.
- **Tests.** Length and range invariants; vertical transmission fidelity matches the error rate statistically; founders in the same region are more similar than across regions; snapshot round trip includes culture.

### F-02 Social learning (Must)

- **Files.** `systems/social/learning.py`.
- **Details.** During each interaction, with probability `learning_rate * similarity` (Axelrod rule: similarity is the fraction of identical features), the learner copies one differing feature from the partner. Learning bias is configurable via `LearningBias`:
  - `NONE`: plain Axelrod, partner is whoever is adjacent.
  - `PARENT`: only learn from parents or kin.
  - `CONFORMIST`: the learner adopts the majority value for a feature among up to 5 neighbours.
  - `PRESTIGE`: copy from the neighbour with the highest recent success (energy rank or offspring count over the last 500 ticks).
  - `PAYOFF`: copy from neighbours whose energy rose most recently. Learning has a small energy cost (`learning_cost`, default 0.05) so it is not free.
- **Tests.** Each bias selects the right model on hand-built neighbourhoods; learning never changes more than one feature per event; with `learning_rate = 0` cultures never change; no learning from dead agents.

### F-03 Culture affects behaviour (Must)

If cultural features do nothing, culture is cosmetic. Define a documented mapping in `docs/culture.md`, stored in config so it is explicit:

| Feature | Effect | Notes |
| --- | --- | --- |
| 0 foraging style | Shifts `food_weight` and `travel_cost_weight` in the decision (value 0 cautious, 4 adventurous) | Changes where agents go |
| 1 sharing norm | Shifts the share threshold and the share amount | Links culture to cooperation |
| 2 territoriality | Radius within which the agent avoids stepping onto tiles near non-kin | Affects spacing |
| 3 mating preference | Weights similarity in mate choice | Links culture to reproductive isolation |
| 4 and 5 | Neutral markers | Used as clean diversity measures |
| 6 and 7 | Reserved for ritual links in Phase G |  |

- **Tests.** Changing a feature changes the intended behaviour by the documented amount in a scripted scenario; neutral features never change the decision.

### F-04 Tag-based preference (Must)

- **Details.** Affinity updates and sharing decisions are modified by tag similarity: `affinity_gain *= 1 + tag_bias * (1 - tag_distance / max_distance)` with default `tag_bias = 0.5`. This is the minimal “in-group” signal. Tag bias can be switched off for ablation.
- **Tests.** Same-tag pairs gain affinity faster; with `tag_bias = 0` no difference; tag distance is symmetric and circular.

### F-05 Group detection (Must)

- **Files.** `src/eidolon/analysis/groups.py` (analysis only; not part of the simulation state).
- **Details.** Every `detect_interval` ticks (default 200), build an undirected weighted graph from relationship stores (nodes are alive agents; edge weight is mean affinity when above `edge_threshold`, default 0.15). Run Louvain community detection (`networkx.algorithms.community.louvain_communities`, seeded). Discard communities smaller than `min_group_size` (default 5). **Persistent identity** across detections: match a new community to an earlier one when the Jaccard overlap of their member sets is at least 0.5; otherwise assign a new analysis ID. Record split and merge events when one old community overlaps several new ones above 0.3, or the reverse. Also compute spatial-cultural groups with DBSCAN on `(x, y, culture)` as a second, independent detector for comparison. `networkx` and `scikit-learn` are analysis extras.
- **Tests.** Planted-partition synthetic graphs recover the planted groups; persistence matching on a scripted drift; split and merge detection on a scripted split; runtime bounded for 5,000 nodes (under 2 seconds).

### F-06 Group metrics (Must)

- `group_count`, `group_size_distribution`, `group_lifetime_distribution`, `within_group_share_rate` versus `between_group_share_rate`, `cultural_distance_within` versus `between` (an F-ST style index), `split_rate`, `merge_rate`, `group_territory_area` (convex hull area per group, also useful for rendering).
- **Tests.** Toy populations with known values.

### F-07 Cultural metrics (Must)

- `cultural_diversity` (number of distinct culture vectors), per-feature Shannon entropy, `regional_similarity` (mean similarity between agents within 5 tiles), `trait_spread_time` (ticks from a new variant’s appearance to 50 percent regional adoption), `mean_tag_distance_between_groups`.

### F-08 Axelrod replication benchmark (Must)

- **Details.** A static mode (`culture.static_benchmark = True`) freezes movement, ageing and reproduction, so agents sit on a lattice (for example 20 by 20 with every cell occupied) and only interact with the four nearest neighbours using plain Axelrod rules. Verify three published qualitative results: (1) with few values per feature (q = 2) the system converges to one culture; (2) with many values (q = 30) it freezes into many small domains; (3) the number of final domains is non-monotonic or sharply transitions near intermediate q (for F = 5, near q of about 15). This is a **replication test** that confirms the interaction logic is sound.
- **Tests.** Stat tests for (1) and (2) over 30 seeds; (3) as a recorded plot, not a hard assertion.

### F-09 Culture experiments (Must)

Run E-F1 to E-F7 (Appendix B): social learning on versus off, each learning bias, tag bias on versus off, copy-error sweep, contact radius sweep, cultural drift in small versus large populations, and whether culture-linked sharing norms raise group survival.

### Phase F gate

- [ ] Cultural traits spread, cluster and drift; ablating learning removes the effect.
- [ ] Axelrod replication passes.
- [ ] Groups detected on at least 5 of 10 seeds persist for 1,000 or more ticks, with higher within-group than between-group sharing.
- [ ] No `tribe`, `group` or `religion` attribute exists on any engine entity (a test greps the agent class for them).
- [ ] Tag `phase-F-done`.

---

## 12. Phase G: Belief, ritual and norms, lite versions (Sprint 11, first half)

**Objective.** Test whether shared costly practices can emerge and persist. Scope is deliberately small. The result must be described honestly: if it works, call it **“ritual-like shared practices”**, not “religion”, unless the detection criteria below are met and documented.

### G-01 Salient events and triggers (Must)

- **Files.** `systems/belief/events.py`, `BeliefConfig(enabled=False)`.
- **Details.** Each agent perceives a small set of **trigger kinds**, only when they occur within its vision radius: `DEATH_NEARBY`, `LOCAL_DROUGHT_START` (large drop in moisture or food around the agent), `FOOD_WINDFALL` (the agent eats a tile that regrew far above average), `HUNGER_CRISIS` (energy below 20 percent), `BIRTH_NEARBY`. A trigger is stored with the tick in a short buffer of 4 entries.
- **Tests.** Each trigger fires on a scripted scenario and not otherwise; buffer bounded.

### G-02 Beliefs and actions (Must)

- **Details.** A belief is `Belief(trigger_kind, action, strength)` where `action` comes from a fixed menu, each with an explicit cost and **no direct physical effect** except the ones that are plainly physical:
  - `GATHER` (move to the group’s most recent gathering tile and stay for 5 ticks, costing foraging time),
  - `FAST` (skip eating for 10 ticks),
  - `OFFER` (leave 2 food units on the current tile instead of eating them),
  - `AVOID_AREA` (do not enter tiles near the trigger location for 100 ticks; physical but also potentially useful),
  - `NONE`. Agents hold up to 5 beliefs. When a trigger fires and a belief exists for it above `act_threshold` (0.3), the agent performs the action with probability equal to its strength. If no belief exists, with probability `exploration` (0.02) it tries a random action and records a tentative belief at strength 0.1.
- **Reinforcement.** After performing an action, look at the agent’s energy change and survival over the next `outcome_window` ticks (default 50). If the outcome is better than the agent’s own recent baseline, `strength += alpha` (0.1); otherwise `strength -= beta` (0.05). Strength is clipped to `[0, 1]`; beliefs below 0.05 are deleted. This reproduces superstition by coincidence: nothing in the world tells the agent the action actually caused the benefit.
- **Tests.** Strength dynamics; deletion threshold; cost of each action applied; reinforcement with scripted outcomes; capacity bound; no belief creation when `enabled=False`.

### G-03 Transmission (Must)

- Beliefs spread through the same social-learning events as culture (F-02): a learner copies one belief (trigger, action) from a partner with strength scaled by `0.5` (a copy starts weaker than the original), with a small error rate that swaps the action. Prestige and conformity biases apply the same way. Use the `BELIEF` RNG stream.
- **Tests.** Copy semantics; error rate statistical test; learner capacity eviction removes the weakest belief.

### G-04 Ritual trust benefit (Must)

- **Details.** If two agents within radius 3 perform the same belief action within the same 10-tick window, each gains `ritual_trust_bonus` (default 0.05) affinity towards the other and they are marked as **co-participants**. Co-participants within the last 300 ticks are more likely to share (threshold lowered by `ritual_sharing_boost`). This is the only mechanism that can make costly ritual pay. Make `ritual_trust_bonus` and `ritual_sharing_boost` separate config values so experiments can zero them independently.
- **Tests.** Co-participation detection window; bonus applied once per window; no bonus when actions differ or one agent is outside the radius.

### G-05 Norm enforcement, lite (Should)

- **Details.** A genome trait `punisher` (0 to 1). If an agent sees a neighbour refuse to return a favour (the cheating from E-05) and its own `punisher` times the norm strength (from cultural feature 1) exceeds a threshold, it pays `punish_cost` (default 2 energy) to reduce the cheater’s energy by `punish_damage` (default 6). Witnesses reduce the cheater’s reputation. Also measure **second-order free riding**: agents that never punish but benefit from punished groups.
- **Tests.** Costs and damages exact; punishment only on witnessed cheating; rates bounded.

### G-06 Detectors and honesty criteria (Must)

- **Files.** `analysis/ritual.py`.
- **Details.** A shared practice is reported as **ritual-like** only if all of these hold in a detected group (F-05): (1) at least 30 percent of members hold the same `(trigger, action)` belief with strength above 0.5; (2) it persists for at least 5 agent generations; (3) the action has a nonzero energy cost; (4) members of the group show a statistically higher within-group sharing rate than a matched control group over the same period (Mann-Whitney, p below 0.05); (5) turning `ritual_trust_bonus` to zero in a matched run reduces the practice’s prevalence by at least half. If (1) to (3) hold but not (4) or (5), call it a **shared habit**. If only (1) holds, call it a **popular belief**.
- **Tests.** Detectors classify hand-built scenarios correctly into the three categories.

### G-07 Experiments (Must)

Run E-G1 to E-G5 (Appendix B): ritual trust bonus sweep (including zero), cost sweep, exploration rate sweep, transmission on or off, and drought frequency versus practice prevalence.

### Phase G gate

- [ ] Beliefs form, spread and fade; reinforcement behaves as specified.
- [ ] Ablation (`ritual_trust_bonus = 0`) removes costly practices.
- [ ] Detector classifies results into the three honest categories.
- [ ] README wording matches the detector’s verified category.
- [ ] Tag `phase-G-done`.

---

## 13. Phase H: Web platform (Sprints 11 to 14)

**Objective.** An interactive website where a visitor creates a world, runs it, inspects agents, sees charts and replays history, with the **engine untouched** by web concerns. Build it in the order below; each step has a working vertical result.

### H-01 Interface layer (Must, Sprint 11)

- **Files.** `src/eidolon/interface/commands.py`, `snapshot_view.py`, `session.py`.
- **Details.** Reuse `SnapshotView` from B-09. Define pure Python command objects: `CreateWorld(config)`, `Start`, `Pause`, `Resume`, `SetSpeed(ticks_per_second)`, `Step(n)`, `Stop`, `Seek(tick)`, `Inspect(agent_id)`, `Save`. `SimulationSession` is a state machine with the lifecycle from the master plan (`CREATED`, `QUEUED`, `INITIALIZING`, `RUNNING`, `PAUSED`, `COMPLETED`, `FAILED`, `CANCELLED`) and explicit allowed transitions. Commands carry a unique `command_id` for idempotency (a duplicate command ID is ignored). The Pygame viewer is refactored to use `SimulationSession` too, which proves the interface works without the web.
- **Tests.** Every transition allowed or rejected correctly; duplicate command IDs ignored; the session drives a simulation end to end without any network code.

### H-02 Wire protocol (Must, Sprint 11)

- **Details.** Control and metadata messages are JSON. State updates are binary frames. Frame layout (little endian): `u8 type` (1 keyframe, 2 delta), `u32 tick`, `u32 agent_count`, then arrays: `u32 id[]`, `u16 x[]`, `u16 y[]`, `u8 flags[]` (bit 0 male, bit 1 hungry, bit 2 low energy, bit 3 mate-ready, bit 4 juvenile), `u8 energy_bucket[]`, `u8 group_hint[]`. A delta frame lists only agents that moved or changed, plus a `died_ids[]` and `born[]` section. A keyframe is sent every 100 ticks and to every newly connected client. Terrain is sent **once** as a compressed binary blob (`biome`, `elevation`, `flora_type` arrays) fetched by REST, and food changes are sent as sparse deltas in separate low-frequency messages (at most 2 per second). The server throttles to at most 20 frames per second regardless of simulation speed; the client interpolates positions between frames.
- **Tests.** Encode then decode equals input; delta applied to a keyframe equals the next keyframe; frame size budget (under 40 KB per keyframe at 5,000 agents compressed); property test with random changes.

### H-03 FastAPI application (Must, Sprint 12)

- **Files.** `apps/api/app/main.py`, `routers/`, `schemas/`, `services/`, `websocket/`.
- **Endpoints (versioned under `/api/v1`).**

| Method and path | Purpose |
| --- | --- |
| `POST /simulations` | Validate a config (Pydantic), create a record, queue a job; returns ID |
| `GET /simulations/{id}` | Status, tick, config summary |
| `POST /simulations/{id}/commands` | Body `{command_id, type, args}` for start, pause, resume, speed, step, stop |
| `GET /simulations/{id}/terrain` | Compressed terrain blob |
| `GET /simulations/{id}/agents/{agent_id}` | Detailed inspection: needs, traits, culture, beliefs, relationships, decision history |
| `GET /simulations/{id}/events?from_tick=&limit=` | Event timeline page |
| `GET /simulations/{id}/metrics?names=&stride=` | Time series for charts |
| `GET /simulations/{id}/snapshots` | Available snapshots for replay |
| `GET /health` and `/ready` | Liveness and readiness |
| `WS /ws/simulations/{id}` | Binary state frames plus JSON control |

- Pydantic models mirror engine config dataclasses (generated or hand-written with a test that asserts parity, so config drift is caught).
- **Tests.** `httpx` plus `pytest-asyncio`: validation errors (400 with clear messages), unknown ID (404), idempotent commands, pagination, WebSocket connect, reconnect and keyframe-on-connect, schema parity test.

### H-04 Worker and job model (Must, Sprint 12)

- **Files.** `apps/worker/main.py`, `runner.py`, `queue.py`.
- **Details.** Stage 1 (local, no Redis): the API spawns a `SimulationSession` in a separate process per simulation, tracked in an in-memory registry. Stage 2 (deployment): replace the registry with a Redis queue: the API enqueues `RunSimulation(sim_id)`; a worker claims it with a **lease** (`SET key worker_id NX PX 30000`, renewed every 10 seconds) so that two workers never control the same simulation; the worker publishes frames to a Redis stream or pub/sub channel `sim:{id}:frames`; the API subscribes and forwards to WebSocket clients. Commands go through `sim:{id}:commands` with the command ID for deduplication. On a worker crash the lease expires, another worker restores from the latest snapshot and continues. Keep the code behind an interface (`SessionHost`) so the local and Redis versions share tests.
- **Tests.** Lease acquisition and expiry (use `fakeredis`), duplicate command delivery ignored, crash recovery from snapshot yields a state equal to an uninterrupted run, concurrency limits enforced.

### H-05 Persistence (Must, Sprint 12)

- **Details.** SQLAlchemy 2 plus Alembic migrations. Tables: `users` (optional at first), `worlds`, `simulations`, `simulation_snapshots` (metadata plus a path or bytea), `simulation_events`, `simulation_commands`, `simulation_metrics` (batched rows every 10 ticks), `agents` (summary rows for notable agents only: founders, long-lived, most offspring). The worker writes in **batches**: events every 100 ticks, metrics every 10 ticks, snapshots every 500 ticks (configurable, with the latest 5 kept plus every 10th). Never write per tick. Use SQLite locally for tests and PostgreSQL in deployment, behind the same repository classes.
- **Tests.** Migrations apply cleanly from empty; repository round trips; batch size limits; restore from the latest snapshot yields a digest equal to the saved one.

### H-06 Quotas, limits and safety (Must, Sprint 12)

- Public limits: at most 3,000 agents and 192 by 192 world per simulation (configurable upward for demos), at most 2 concurrent simulations per client, auto-pause after 5 minutes without a connected viewer, auto-delete after 7 days, request size limits, rate limiting per IP on creation, input validation on every config value with the engine’s `validate()`. No arbitrary code or config path overrides from clients. Structured JSON logging with a correlation ID per simulation.
- **Tests.** Each limit rejects with a clear error code; idle auto-pause; rate limiting.

### H-07 Frontend (Must, Sprint 13)

- **Stack.** Next.js (App Router), React, TypeScript, Tailwind, PixiJS for the world, Recharts for analytics, a small state store (Zustand), `zod` for form validation.
- **Pages and components.**
  - **Observatory.** Pixi canvas: terrain drawn once into a texture; agents as instanced sprites (`ParticleContainer`) coloured by sex or state; camera pan and zoom; overlays (food, temperature, moisture, groups as translucent hulls); click to select an agent; controls (pause, resume, speed, step); tick and ticks-per-second display; connection status.
  - **Agent Explorer.** Side panel loading `GET /agents/{id}`: needs bars, traits, culture, beliefs, relationships, lineage links, recent decisions.
  - **Analytics.** Recharts line charts (population, food, trait means, diversity, group counts, inequality) with brush selection; data from `/metrics`.
  - **Timeline.** Event feed with filters (births, deaths, droughts, group splits) and a scrubber that requests a snapshot for replay.
  - **Configuration.** Form with presets (Small demo, Large demo, Harsh world, Cooperative world), seed input, validation matching the API.
- **Network hook.** One WebSocket hook with reconnect (exponential backoff), keyframe resync, and frame decoding in a Web Worker so decoding never blocks rendering.
- **Tests.** `vitest` unit tests for frame decoding, interpolation, store reducers and form validation; a Playwright smoke test (create world, see agents move, pause, select an agent, change speed); visual snapshot of the config page.

### H-08 Replay and demo mode (Must, Sprint 14)

- **Details.** Replay: the client requests a snapshot near a tick and then re-simulates on the server (a replay session) at chosen speed, or plays a recorded frame file for the featured demo. **Demo mode:** ship a recorded 5,000-tick run (binary frame file plus metrics) in the frontend repository so the site shows something instantly even if the worker is down or cold. This is the most important reliability feature for interviews.
- **Tests.** Frame file playback is deterministic; fallback triggers when the API health check fails.

### H-09 Containers and deployment (Must, Sprint 14)

- **Details.** `docker/Dockerfile.api`, `Dockerfile.worker` (multi-stage, slim Python 3.12, non-root user, pinned dependencies from `uv.lock` or `requirements.lock`), `docker-compose.yml` for local development (api, worker, postgres, redis), `.env.example`. Deployment: frontend on Vercel, API and worker as separate always-on Render services (no free tier that sleeps), PostgreSQL on Supabase, Redis managed (Upstash or Render). GitHub Actions deploys on tags after tests pass. Health checks, restart policy, graceful shutdown (worker snapshots on SIGTERM). Cost note in `docs/deployment.md`.
- **Tests.** Containers build in CI; a compose-based integration test creates a simulation through the API and reads frames over the WebSocket.

### H-10 Web observability (Should)

- Request and WebSocket metrics, simulation tick rate per worker, queue depth, error tracking (Sentry optional), and an `/admin/status` page protected by a token.

### Phase H gate

- [ ] A stranger can open the URL, create a world with at least 1,000 agents, watch it run smoothly, inspect an agent, view charts and see the timeline.
- [ ] Closing the browser does not stop the simulation; reconnecting resumes viewing.
- [ ] Worker crash recovery tested.
- [ ] Demo mode works with the API turned off.
- [ ] Tag `phase-H-done`.

---

## 14. Phase I: Polish, results and release (Sprint 14 and the July buffer)

**Objective.** Make the project legible, verifiable and demonstrable. Interviewers will read the README, run a demo and inspect a few files. Everything they see must be true.

### I-01 Results book (Must)

- `docs/results/` contains one page per research question: hypothesis, setup, plots, statistics, interpretation, and the reproduction command. Include at minimum: scaling curve, seasons and memory effect, selection on vision, kin selection, culture clustering with the Axelrod replication, group detection, ablation matrix and the ritual honesty classification.
- Every number quoted in the README links to a stored result.

### I-02 Ablation report (Must)

- Run X-05 on the final configuration with 20 replicates per condition. Publish the table and a short paragraph per mechanism: does it matter, and by how much.

### I-03 Benchmarks table (Must)

- Final numbers for 1,000, 5,000 and 10,000 agents (ticks per second, memory, viewer FPS, web frame rate) with the reference machine specification. Publish only measured values.

### I-04 README rewrite (Must)

- Sections: one-paragraph pitch; animated GIF or short video of the viewer; feature list with a verification link for each feature; quick start (three commands); architecture diagram; how to run experiments; benchmarks; limitations; roadmap; link to the live demo. Delete every claim that is not backed by a test or result.

### I-05 Architecture documentation (Must)

- `docs/architecture.md` with the layered diagram, tick order diagram, data flow for the web path, RNG stream table, lifecycle state machine, and ADR index. Make sure each ADR has the five required parts (context, problem, alternatives, decision, consequences).

### I-06 Quality sweep (Must)

- Coverage at or above the target; no skipped tests without a reason; `ruff` clean; `mypy` clean in the strict packages; dependency audit (`pip-audit`); license file; version tag `v1.0.0`; changelog finalized.

### I-07 Demo script and interview preparation (Must)

- `docs/demo-script.md`: a 5-minute walkthrough (create a world, let it run, show seasons and a drought, inspect an agent, show groups, open analytics, show the replay). A second 2-minute version.
- `docs/talking-points.md`: for each of the following, three bullets (what it is, the hard problem, the decision you made): determinism and RNG streams; scaling from objects to arrays; process separation and snapshots; experiment framework and statistics; emergent group detection and honesty criteria; web protocol and worker leases; testing strategy.
- Resume bullet template (fill with **measured** values only): *Built a deterministic multi-agent simulation engine in Python (N agents at T ticks/s) with NumPy-vectorized world state, a reproducible experiment framework (parallel sweeps, bootstrap statistics, ablations), and an interactive FastAPI, WebSocket and Next.js/PixiJS observatory deployed on Render and Vercel; X tests with Y percent coverage.*

### I-08 Bug bash and rehearsal (Must, July buffer)

- Run the demo script three times on a clean machine. Fix every failure. Test the website on a phone and on a slow network. Test with the worker turned off (demo mode must work).

### Phase I gate (the release gate)

- [ ] README is fully truthful and links to results.
- [ ] Live demo URL works; demo mode works when the API is down.
- [ ] Benchmarks, results book and ablation report committed.
- [ ] Tag `v1.0.0`.

---

## 15. Phase J: After July (stretch roadmap, with enough detail to resume)

Do **not** start these before the release gate. Each is written as a short spec so the work can resume in another session.

| ID | Feature | Spec in brief | Key proof |
| --- | --- | --- | --- |
| J-01 | Economy | Inventories with several goods; local, subjective valuations; bilateral trade when both gain; property claims with upkeep; specialization from skill differences. Conservation tests for goods. | Gini and specialization appear without being coded; removing trade removes specialization |
| J-02 | Conflict and alliances | Theft and fights with risk; defence by allies with high affinity; war as detected group-level conflict, not a scripted state. | Alliances form among high-affinity groups |
| J-03 | Institutions | Prestige scores, leadership turnover, detected settlements (stable density clusters with shared claims), detected roles from behaviour clustering. | Long-lived settlements across seeds |
| J-04 | Fauna | Herbivores and predators as separate agent species on the shared world, with trophic energy transfer. Requires multi-species support in the trait registry and the occupancy grid. | Lotka-Volterra-like cycles |
| J-05 | Disease | Transmission by proximity with a heritable resistance trait and social consequences (avoidance, quarantine behaviour). | Outbreak dynamics and selection for resistance |
| J-06 | Learning agents | Reinforcement learning for a subset of agents, or the neuroevolution brains from D-06 extended with learning during life. | Learned policies outperform utility baseline in some regimes |
| J-07 | Language and naming | Agents invent arbitrary signals for events and converge through a naming game; an LLM may only be used **after the fact** to narrate detected events in the UI. | Convergence to shared vocabulary in groups |
| J-08 | Multi-user | Accounts, saved worlds, sharing links, public gallery of notable runs. | Auth tests, quota tests |
| J-09 | GPU or compiled core | Numba or Rust for the hottest loops if profiling demands it. | 5 to 10 times speedup with identical digests |

Status after review: J-01 to J-03 are expanded into full phases K and L, J-05 into Phase M, J-07 into Phase N, and J-06 stays as D-06. Emergent technology is a new full phase (Phase T). All of these are in sections 16 to 22.

---

## 16. Review additions: what else the guide needed

A review of sections 0 to 15 against the project vision (autonomous agents, emergent culture, technology, economy, conflict, communication, a fast engine, a rigorous experiment framework and a live demo) found gaps in architecture, ecology, life history, tooling, scientific method and demo features. Each gap is a task below. Tasks use the same card format and the rules of section 0.1. Tier meanings are unchanged (Must, Should, Stretch). Version **v1.0** means the July 2027 release; **v2.0** means after the release gate (section 22).

| ID | Task | Tier | Version | When |
| --- | --- | --- | --- | --- |
| A-11 | System pipeline and registry | Must | v1.0 | Sprint 2, before Phase B |
| A-12 | Invariant checker, crash dumps, config fuzzing | Must | v1.0 | Sprint 2 |
| C-13 | Time-scale calibration | Must | v1.0 | Sprint 6 |
| X-11 | Statistical hygiene: predictions, seed sets, corrections | Must | v1.0 | Sprint 7 |
| C-09 | Rivers, lakes and island modes | Should | v1.0 | Sprint 7 |
| C-11 | Overuse feedback and soil fertility | Should | v1.0 | Sprint 7 |
| C-12 | Thermal stress | Should | v1.0 | Sprint 7 |
| D-07 | Life stages and parental care | Should (Must if Phase T is built) | v1.0 | Sprint 8 |
| X-08 | Sensitivity analysis | Should | v1.0 | Sprint 8 |
| X-10 | Open-endedness metrics | Should | v1.0 | Sprint 10 |
| X-09 | Regime search for interesting worlds | Should | v1.0 | Sprint 11 |
| H-11 | Observer interventions and scenarios | Should | v1.0 | Sprint 13 |
| I-09 | Chronicle and agent biographies | Should | v1.0 | Sprint 14 |
| X-12 | Results index site | Should | v1.0 | Sprint 14 |
| X-13 | Reproducibility container | Should | v1.0 | Sprint 14 |
| I-10 | Notebooks and extension guide | Should | v1.0 | July buffer |
| C-10 | Material resource layers | Stretch | v2.0 | with Phase K |
| H-12 | Forking worlds (counterfactual branches) | Stretch | v2.0 | after release |
| T | Emergent technology and agriculture | Should (T-lite) | v1.0 option, full v2.0 | section 17 and 22 |
| K, L, M, N | Economy, conflict and institutions, disease, signals | Stretch | v2.0 | sections 18 to 21 |

The v1.0 plan has little slack. Only the four Must items are added to the fixed schedule. Should items fill slack in the order of the table; if a sprint slips, drop them from the bottom of the table upward.

### A-11 System pipeline and registry (Must)

- **Goal.** Adding a mechanism should mean adding one file and one registration line, not editing `Simulation.step()`. With about ten new systems coming, this keeps the core readable and testable.
- **Files.** Create `src/eidolon/core/system.py`, `src/eidolon/core/pipeline.py`; edit `core/simulation.py`.
- **Details.** Define a `System` protocol with: `name: str`; `stream: str | None` (the RNG stream name it uses); `is_enabled(config) -> bool`; `setup(sim)`; `update(sim, tick)`; `metrics() -> list[MetricSpec]`; `save_state() -> dict`; `load_state(state: dict)`. `pipeline.py` holds one ordered list, `TICK_ORDER`, naming every system. Migrate the existing behaviour into systems **without changing the order or any random draw**: `FoodGrowthSystem`, `FloraSpreadSystem`, `AgentUpdateSystem` (needs, decision, movement, eating), `ReproductionSystem`, `ClockSystem`. Later phases add `ClimateSystem`, `FloraLifecycleSystem`, `SocialSystem`, `CultureSystem`, `BeliefSystem`, `TechSystem` and so on, each registered with a position in `TICK_ORDER`. The pipeline records per-system wall time (used by the benchmark harness, B-01), skips disabled systems entirely (no random numbers consumed), and includes every system’s `save_state` in snapshots.
- **Tests.** Digests of the golden runs are unchanged after migration; execution order equals `TICK_ORDER`; a disabled system is never called and consumes no random numbers; snapshot round trip includes system state; a dummy test system registered at runtime runs, records metrics and saves state; duplicate names are rejected.
- **Done when.** `Simulation.step()` contains no mechanism-specific code, only a loop over the pipeline.

### A-12 Invariant checker, crash dumps and config fuzzing (Must)

- **Goal.** Catch bugs early and make every failure reproducible.
- **Files.** `src/eidolon/core/invariants.py`, `src/eidolon/run.py`, `tests/fuzz/test_config_fuzz.py`, `tests/soak/test_soak.py`.
- **Details.**
  - `Simulation.check_invariants()` verifies: agent IDs unique; occupancy grid agrees with agent positions; food within `[0, capacity]`; energy and hunger within bounds; no NaN or infinity in any float field or array; relationship stores within capacity; culture values in range; each system’s own `check(sim)` hook (for example technique prerequisites once Phase T exists). It runs every tick in tests and every N ticks when the environment variable `EIDOLON_DEBUG=1` is set.
  - On any exception, `run.py` writes `crash_<tick>.json.gz` (snapshot, traceback, config, seed, git commit) and `python -m eidolon.run --replay-crash <file>` reloads it and steps to the failing tick.
  - Config fuzzing: a `hypothesis` strategy builds random **valid** configs (ranges derived from `validate()`), runs 150 ticks on a 24 by 24 world with invariants on, and asserts no crash, no NaN, and non-negative population. Nightly CI runs 200 examples.
  - Soak test (marked `slow`): 200,000 ticks on a small world; peak memory growth under 5 percent after warm-up; invariants hold at the end.
- **Tests.** Each invariant fails on a deliberately corrupted state (one test per invariant); crash dump round trip reproduces the failure; fuzz strategy only yields configs that pass `validate()`.

### C-13 Time-scale calibration (Must)

- **Goal.** Choose time units that make evolution and culture possible to observe. At present `old_age_start` is 800 ticks and maturity is 50, but C-02 suggests a 400-tick year, which would give an agent only about two seasons of life.
- **Details.** Define 1 tick as a fixed unit and set `year_length_ticks` so that a typical life spans 8 to 15 years: start with **120 ticks per year** (an agent that reaches old age at 800 ticks has lived about 6.7 years). Treat the earlier default of 400 as superseded. Add metrics `mean_lifespan_years`, `mean_generation_time` (mean parent age at the birth of offspring) and report experiment lengths in **generations**, not ticks (an experiment that should show cultural or technological change needs at least 100 generations; plan runtime accordingly with the Phase B speeds). Put the chosen values in `configs/ecology.toml` and an ADR.
- **Tests.** Metric correctness on scripted lives; seasonal period equals the configured year length; calibration script prints generations per 10,000 ticks.

### X-11 Statistical hygiene (Must)

- **Goal.** Make experimental claims defensible and avoid fooling yourself.
- **Files.** `src/eidolon/experiments/predictions.py`, `experiments/predictions/<id>.json`.
- **Details.** Two disjoint seed sets: **exploratory** (seeds 0 to 999, used freely while developing) and **confirmatory** (seeds 1000 to 1999, used once per experiment after the prediction is committed). A prediction file records hypothesis, metric, expected direction, minimum effect size, created date and git commit. The runner refuses to write `confirmatory` results unless the prediction file exists and was committed before the run. Ablation matrices and sweeps apply Holm-Bonferroni correction to p-values. Reports label each result confirmatory or exploratory and list refuted predictions **first**. Negative results are kept in the results book.
- **Tests.** Holm correction against hand-computed values; seed sets are disjoint; confirmatory run without a prediction is refused; report ordering.

### C-09 Rivers, lakes and island modes (Should)

- **Goal.** Geography that creates barriers, corridors and isolated populations (needed for isolation, migration and diffusion experiments).
- **Files.** `src/eidolon/generation/hydrology.py`, `WorldConfig.geography`, `world/fields.py` (new `river` layer).
- **Details.** `geography` is one of `default`, `islands`, `archipelago`, `pangaea`: multiply elevation by a seeded radial or ridge mask so that the land forms the requested shape. Rivers: fill depressions (priority-flood), compute flow direction (steepest descent over 8 neighbours), compute flow accumulation, mark tiles above `river_threshold` and above sea level as river tiles. Effects: moisture bonus within 3 tiles with falloff, fertility bonus, crossing cost multiplied by 3 except at fords (river tiles with low accumulation). Lakes are the filled depressions.
- **Tests.** Flow paths are acyclic and end at sea or a lake; accumulation conserves cell counts; archipelago mode yields at least 2 disconnected land components (BFS check) while pangaea yields one; deterministic by seed; fords exist.

### C-10 Material resource layers (Stretch, v2.0)

- Layers `stone`, `clay`, `ore` placed from elevation and biome noise, each a float richness array. Gathering depletes richness slowly. Needed for Phase T v2 (material recombination) and Phase K (goods). Tests: placement determinism, depletion bounds.

### C-11 Overuse feedback and soil fertility (Should)

- **Details.** `OveruseConfig(enabled=False, overgraze_threshold=0.05, overgraze_death_probability=0.02, fertility_loss=0.02, fertility_recovery=0.0003)`. A new `soil_fertility` layer in `[0, 1]` scales food capacity. When an agent eats a tile below the threshold fraction of capacity, the flora may die and fertility drops. Fertility recovers while food is above 50 percent of capacity. This allows a tragedy-of-the-commons collapse, a regional migration wave and slow recovery.
- **Tests.** Formula checks; fertility stays in `[0, 1]`; recovery only above threshold; no effect when disabled. Experiments E-C8 and E-C9 (Appendix B+).

### C-12 Thermal stress (Should)

- **Details.** `ThermalConfig(enabled=False, comfort_low=0.35, comfort_high=0.75, thermal_cost=0.5)`. Extra energy decay per tick equals `thermal_cost * distance_outside_comfort_band` using the **effective** temperature (so winter matters), multiplied by `(1 - thermal_buffer)`. `thermal_buffer` is 0 for now, raised later by shelter and fire techniques (Phase T) and by a heritable `cold_tolerance` trait (add to the trait registry, with an upkeep cost). This is what makes cold and hot biomes dangerous and gives some inventions real value.
- **Tests.** Cost formula; buffer and trait reduce cost; zero cost inside the band; off means identical digests.

### D-07 Life stages and parental care (Should; Must if Phase T is built)

- **Goal.** Juveniles that depend on adults, so that teaching, kin ties and quality-versus-quantity trade-offs exist.
- **Files.** `src/eidolon/systems/life_history.py`, `LifeHistoryConfig`, trait `parental_investment` (0 to 1).
- **Details.** `LifeHistoryConfig(enabled=False, care_period=150, care_radius=3, care_energy_per_tick=0.4, care_loss=0.2, orphan_mortality_multiplier=3.0, juvenile_foraging_efficiency=0.5, follow_weight=0.6)`. Juveniles (age below maturity) forage at half efficiency and cannot reproduce. Each living parent within the care radius transfers `care_energy_per_tick * parental_investment` energy per tick to a hungry juvenile (the juvenile receives `1 - care_loss` of it) while the parent keeps an energy reserve. Juveniles move toward a living parent with weight `follow_weight`. Orphans have their mortality multiplied. Higher investment raises offspring survival but lengthens the parent’s reproductive cooldown, giving a genuine quality versus quantity trade-off.
- **Tests.** Energy conserved except the stated loss; juveniles follow parents; orphan multiplier applied once; investment trait shows both a benefit and a cost in a scripted scenario; off means identical digests.
- **Experiments.** E-D7 (quality versus quantity under scarcity), E-D8 (orphan effect on lineage persistence).

### X-08 Sensitivity analysis (Should)

- **Details.** `experiments/sensitivity.py`: Latin hypercube sampling over chosen parameters (200 samples, 3 replicates each), then Spearman and partial rank correlation between each parameter and each outcome metric. Output a tornado plot and a ranked table; use it to pick which five parameters to document and tune first.
- **Tests.** On a synthetic model with known sensitivities the ranking is recovered; sampling is reproducible and covers each parameter range evenly.

### X-10 Open-endedness metrics (Should)

- **Details.** `analysis/activity.py`: track **components** (binned trait clusters, culture vectors, beliefs, techniques, groups). For each, record first appearance and persistence. Compute novelty rate (new components per 1,000 ticks), mean persistence, and cumulative adaptive activity. Compare with a **neutral shadow run** (selection and learning effects removed) to classify a run as bounded or ongoing in novelty. Plot both.
- **Tests.** Synthetic component timelines with known novelty and persistence give exact values; shadow run uses the same seed with the specified mechanisms disabled.

### X-09 Regime search (Should)

- **Details.** `experiments/search.py`: define `interestingness(result)` as a weighted score: survival to the end, population coefficient of variation inside a target band, cultural diversity (entropy), number of persistent groups, maximum technology level (when Phase T exists), and zero invariant violations. Run random search, then a simple evolution strategy (population 20, mutation of config values within validated bounds) to find configurations that score high. Save the top configurations as presets (`configs/presets/*.toml`) used by the web demo, for example “Cooperative world”.
- **Tests.** Optimizer finds the optimum of a known test function; reproducible for a seed; every saved preset passes `validate()`.

### H-11 Observer interventions and scenarios (Should)

- **Details.** Whitelisted interventions as commands: `SpawnFood(x, y, radius, amount)`, `TriggerDrought(x, y, radius, strength, duration)`, `AddAgents(count, region)`, `RemoveAgents(selection)`, `SetParameter(path, value)` for a short allow-list of runtime parameters. Each takes effect at the next tick, is written to the event log as `INTERVENTION`, and replays identically (a snapshot plus the command log reproduces the run exactly). Public quotas apply. Scenario presets live in `configs/scenarios/*.toml` with a one-line description: Great Drought, Island Isolation, Two Peoples Meet, Bountiful Valley, Overgrazed Plain. UI: a toolbar and scenario picker in the Observatory.
- **Tests.** Replay with the intervention log equals the original digest; non-whitelisted parameters are rejected; bounds enforced; every intervention appears in the event log.

### I-09 Chronicle and agent biographies (Should)

- **Details.** `analysis/chronicle.py` detects notable events from the event log and metrics: population milestones, a drop of 50 percent within 200 ticks, droughts and their toll, group founding, splitting, merging and dissolution, migration waves (centroid shift of a group), new cultural variants spreading, the ritual classification (G-06), techniques first appearing and becoming widespread (Phase T), notable agents (most offspring, longest lived, most innovative). Each entry is `ChronicleEntry(tick, kind, importance 1 to 5, text, refs)` with text from deterministic templates. `AgentBiography(agent_id)` composes a life summary from events: birthplace and parents, bonds, learned techniques, offspring, cause of death. An optional offline script may ask a language model to rewrite entries as prose after the fact; it is cached, never used inside the simulation and not a core dependency.
- **Tests.** Detectors on scripted event logs; templates produce expected text; output is deterministic; importance ordering.

### X-12 Results index site (Should)

- `python experiments/build_index.py` writes `results/index.html`: one row per experiment with hypothesis, status (confirmed, refuted, exploratory), a thumbnail of the key plot and a link to its report. Publish with GitHub Pages. Test: index builds from fixture manifests and lists every manifest.

### X-13 Reproducibility container (Should)

- `docker/Dockerfile.experiments` with pinned dependencies; `docker run eidolon-exp run E-C5 --workers auto` reproduces a stored result. CI builds the image and runs a smoke experiment. Test: container smoke run matches the stored smoke digest.

### I-10 Notebooks and extension guide (Should)

- `notebooks/01_run_and_plot.ipynb`, `02_experiment_walkthrough.ipynb`, `03_add_a_trait.ipynb`, and `docs/extending.md` explaining how to add a trait, a system, a metric, an experiment and a config section, with a worked 20-minute example. CI executes the notebooks as smoke tests. This shows engineering maturity and lets another person extend the project.

### H-12 Forking worlds (Stretch, v2.0)

- A viewer picks a snapshot, changes a config value or applies an intervention and runs a **branch** next to the original (split view with synchronized charts). Relies on deterministic snapshots (A-04) and the command log (H-11). Tests: branch with no changes equals the original digest; branch with a change diverges after the change tick.

### Trait roadmap (which phase introduces which trait)

| Trait | Introduced | Used by | Cost or trade-off |
| --- | --- | --- | --- |
| vision radius, metabolic rate, feeding efficiency | existing | perception, energy | upkeep (D-02) |
| memory capacity | D-03 | spatial memory | upkeep per slot |
| fertility | D-03 | reproduction | energy per birth |
| lifespan factor | D-03 | mortality | later maturity |
| boldness | D-03 | travel, risk | hazard mortality |
| parental investment | D-07 | parental care | longer cooldown |
| cold tolerance | C-12 | thermal stress | upkeep |
| generosity, sociability, reciprocity | E-04, E-05 | sharing | exploitation risk |
| punisher | G-05 | norms | punishment cost |
| curiosity | T-04 | innovation | foraging time lost |
| aggression, strength | L-02 | conflict | injury risk, upkeep |
| resistance | M-01 | disease | upkeep, fertility |

---

## 17. Phase T: Emergent technology and agriculture

**Objective.** Let agents discover, spread, improve, lose and rediscover techniques, so that technological progress is an outcome of population, geography, learning and chance, never a script. Hard rules for this phase:

1. **No authored order.** There is no list of ages, no “unlock at tick N” and no research points. The *space of possible inventions* is generated from the world seed; *which* inventions are found, *when*, *by whom*, whether they spread and whether they survive is decided by the simulation.
2. **Every technique has a cost and an effect** that changes a real engine quantity.
3. **Knowledge lives only in agents.** A technique no one holds is gone, and may be found again.
4. **Eras are labelled afterwards** by detectors, never stored as engine state.
5. Everything is behind `TechConfig.enabled = False`.

**Prerequisites.** Phases A to F (pipeline, social learning, culture), D-07 (parental care, for teaching), C-12 (thermal stress, so shelter and fire matter), C-09 (rivers and islands, for isolation experiments), C-11 (overuse feedback, so agriculture has consequences). Without D-07 and C-12, build only T-01 to T-06 and treat the results as preliminary.

**Scientific basis.** Cumulative cultural evolution (Henrich and others): larger, better-connected populations hold and improve more complex skills; small isolated ones lose them. Adjacent-possible innovation (Kauffman): new inventions combine what is already known. Both are testable predictions for this phase.

### T-01 Effect hooks (Must)

- **Goal.** Give technique effects a place to plug in without special cases.
- **Files.** `src/eidolon/systems/tech/effects.py`; edits to the eating code, movement cost (C-04), thermal stress (C-12), parental care (D-07).
- **Details.** A `TechModifiers` object is computed **per agent when its knowledge or skill changes** (not every tick) and cached on the agent row: `yield_multiplier`, `move_cost_multiplier`, `food_energy_multiplier`, `storage_capacity`, `spoilage_rate`, `thermal_buffer`, `vision_bonus`, `juvenile_mortality_multiplier`, `defence_multiplier`, `disease_resistance` (the last two are inert until Phases L and M). Engine code reads the modifier with a default of the neutral value, so nothing changes while the feature is off.
- **Tests.** Neutral modifiers leave digests unchanged; each hook applies its modifier exactly once; modifiers are recomputed after a knowledge change and not otherwise.

### T-02 Technology landscape (Must)

- **Goal.** Generate the hidden space of possible techniques from a seed.
- **Files.** `src/eidolon/systems/tech/landscape.py`.
- **Details.** `TechConfig(enabled=False, techniques=48, levels=6, landscape_seed=None)`. If `landscape_seed` is `None`, use the simulation seed; setting it separately lets an experiment keep the **same landscape** while varying the dynamics (essential for fair comparisons). Generation, drawn from the `TECH` stream:
  - Techniques are spread evenly over levels 0 to 5 (8 per level).
  - Level 0 techniques need no prerequisites but need a local **affordance** (near a tree, rock, water, grass, or anywhere). This makes geography matter.
  - A technique of level L at least 1 has 1, 2 or 3 prerequisites (probabilities 0.50, 0.35, 0.15), at least one from level L minus 1 and the rest from any lower level.
  - **Complexity** `c = 1 + L + 0.5 * (number of prerequisites)`.
  - Each technique gets one **effect** from the catalogue below, with the effect type drawn from level-dependent weights, and a magnitude that grows with level.
  - The landscape is stored as arrays (`level`, `prereq_mask` as a 64-bit integer, `affordance`, `effect`, `magnitude`, `complexity`, `cost`) and saved in snapshots.
- **Effect catalogue** (hooks from T-01; effects whose hook phase does not exist yet stay inert):

| Effect | Hook | Magnitude per level | Cost | Cap |
| --- | --- | --- | --- | --- |
| Foraging yield | food taken per eating action | +10 percent | 0.1 energy per use | 2.5 times |
| Efficient travel | terrain move cost | minus 8 percent | none | minus 50 percent |
| Food processing | energy gained per food unit | +8 percent | 0.05 energy per use | 1.8 times |
| Storage | carried food capacity and spoilage | +5 units | 2 percent spoilage per tick of stored food | 30 units |
| Cultivation | enables planting and tending (T-07) | none | planting 2 energy | none |
| Shelter | thermal buffer | minus 25 percent thermal cost | 10 energy to build, small upkeep | minus 75 percent |
| Fire | extra thermal buffer and food processing | minus 15 percent thermal cost | fuel: 0.05 energy per tick when used | minus 60 percent |
| Childcare | juvenile mortality | minus 15 percent | parent energy | minus 60 percent |
| Observation | vision bonus | +1 tile at levels 2 and 4 | none | +2 tiles |
| Weapons and defence | defence multiplier (Phase L) | +10 percent | upkeep | 1.6 times |
| Medicine | disease resistance (Phase M) | +10 percent | herb gathering time | 0.6 |

- **Tests.** Same seed gives identical landscape; graph is acyclic and every prerequisite has a lower level; each non-zero-level technique has at least one prerequisite from the level directly below; complexity formula; effect magnitudes within caps; `landscape_seed` independent of the simulation seed when set; different seeds give different landscapes.

### T-03 Knowledge store (Must)

- **Files.** `src/eidolon/systems/tech/knowledge.py`.
- **Details.** A dense matrix `skill[agent_slot, technique]` of `float32` in `[0, 1]`; known means skill above 0. A matching `known_mask[agent_slot]` (64-bit integer) is derived for fast prerequisite tests. If agents are still objects, keep an `agent_id -> slot` map with a free list so rows are reused when agents die. Include in snapshots. At 5,000 agents and 48 techniques this is under 1 MB.
- **Invariant (checked by A-12).** An agent never has skill above 0 in a technique whose prerequisites it does not know.
- **Tests.** Mask matches matrix; slot reuse clears the row; snapshot round trip; the invariant holds through births, deaths and learning in a property test.

### T-04 Discovery (Must)

- **Goal.** Agents occasionally find new techniques by trying things.
- **Details.** Genome trait `curiosity` (0 to 1, with an upkeep cost through lost foraging time: a tinkering agent skips its movement that tick). Each tick an agent tinkers with probability `p_tinker = innovation_rate * curiosity * surplus`, where `surplus` is 1 if energy is above 60 percent and hunger below 20 percent, otherwise 0.1. Defaults: `innovation_rate = 0.0002`. A tinkering agent picks uniformly among its **adjacent-possible** techniques: not known, all prerequisites known (`(prereq_mask & ~known_mask) == 0`), and its affordance satisfied by the agent’s surroundings (checked against the occupancy and world layers in a radius of 2). Success probability is `base_success / complexity` with `base_success = 0.3`. A successful discovery sets skill to `initial_skill = 0.3`, logs an `INNOVATION` event (agent, technique, tick, place) and notes whether the technique already exists elsewhere (for independent-invention detection). Vectorized over agents with NumPy, using the `TECH` stream in agent ID order.
- **Tests.** Only adjacent-possible techniques are ever discovered; affordance is respected; discovery rate statistically matches the formula over many trials; curiosity zero never discovers; surplus gating; deterministic given seed.

### T-05 Transmission (Must)

- **Goal.** Techniques spread by watching, teaching and prestige, with realistic loss.
- **Details.** Hooks into the interaction pass (E-04, F-02):
  - **Observation.** A learner within `observe_radius` (2) of a teacher who **used** a technique this tick (using happens when its effect applies: eating, moving, building) may learn it if it knows all prerequisites. Probability `p = learn_rate / (1 + complexity) * bias`, `learn_rate = 0.05`, where `bias` follows the culture learning bias (prestige, conformist, payoff) from F-02.
  - **Teaching.** A parent teaches a juvenile child within care radius (D-07) with probability multiplied by `teach_boost = 4`, up to the number of techniques `teach_per_tick = 1`.
  - **Copy loss.** The learner starts at `skill_learner = skill_teacher * (1 - copy_loss) + noise` with `copy_loss = 0.15` and Gaussian noise of standard deviation 0.05, clipped to `[0, 1]`. Copying therefore loses a little fidelity every time; improvement comes only from practice and tinkering (T-06). This is the mechanism behind the demographic effect: only large, connected groups keep enough good teachers to hold complex skills.
- **Tests.** Probability formula; prerequisites enforced; teaching boost applies only to kin juveniles; copy loss lowers skill on average; skills remain in `[0, 1]`; no learning from dead agents; transmission off means no spread.

### T-06 Practice, improvement, decay and costs (Must)

- **Details.** Using a technique raises skill by `practice_gain * (1 - skill)` (`practice_gain = 0.02`). Skill falls by `decay_rate = 0.0005` per tick of non-use, applied lazily every 100 ticks. The effect size equals `magnitude * skill`. Costs from the catalogue are charged at each use. **Diminishing returns and caps** (catalogue) prevent runaway growth, and a per-agent limit of `max_active_techniques = 12` (practising more has time costs) keeps behaviour realistic.
- **Tests.** Practice curve and decay; caps enforced; cost charged exactly once per use; active limit; modifiers refreshed after skill changes.

### T-07 Cultivation and agriculture (Must for the phase to matter)

- **Goal.** Allow agents to plant and tend, so that farming-like behaviour and settled life can emerge.
- **Files.** `src/eidolon/systems/tech/cultivation.py`; new world layers `cultivated` (bool), `cultivator_id` (int32), `cultivation_age` (int32); `soil_fertility` from C-11.
- **Details.** Requires a technique with the Cultivation effect. Actions:
  - **PLANT:** on an empty, suitable, unoccupied-by-flora tile within 1 tile of the agent: cost 2 energy; sets flora to the most common local type and marks the tile cultivated with the planter as cultivator.
  - **TEND:** on adjacent cultivated tiles: costs 0.2 energy per tick; multiplies growth rate by `1 + 0.5 * skill`.
  - **HARVEST:** ordinary eating gets the yield multiplier on cultivated tiles.
  - Cultivation reduces soil fertility on each harvest by `cultivation_fertility_loss = 0.01`; fallow tiles recover slowly. Exhausted fields reduce yield and push agents to start new ones elsewhere (shifting cultivation) or to migrate.
  - The decision utility treats a remembered cultivated tile as a food patch (C-05 memory entries flagged as field), so a **home field** emerges without a scripted home.
  - Ownership: `cultivator_id` is recorded as a hint only. It has no legal force until Phase K introduces property.
- **Tests.** Planting rules and costs; tending multiplier; fertility loss and recovery; fields appear only after the technique is known; with the technique absent the code path never runs; cultivation raises food capacity locally in a scripted scenario.

### T-08 Detectors and metrics (Must)

- **Files.** `analysis/tech.py`.
- **Metrics registered.** `techniques_known_mean`, `techniques_present` (held by at least one agent), `techniques_widespread` (at least 10 percent of agents), `max_level_present`, `max_level_widespread`, `innovation_events_per_1000_ticks`, `tech_loss_events` (a technique that had at least 5 percent prevalence drops to no holders), `independent_inventions` (the same technique discovered in two places before diffusion), `adoption_time_median` (ticks from first appearance to 50 percent regional adoption), `mean_skill`, `yield_multiplier_mean`, `cultivated_fraction`, `carrying_capacity_ratio` (population supported compared with the same world without cultivation, estimated from paired runs).
- **Era detection.** The era of level L begins when a level-L technique has been widespread (at least 25 percent prevalence) for at least 200 ticks. The detector reports the first such tick, the technique and the discovery site. A **cultivation transition** begins when at least 10 percent of agents’ food intake comes from cultivated tiles. Diffusion curves are fitted with a logistic function to report adoption speed. All of this is analysis output only.
- **Tests.** Detectors on scripted histories with known answers (a planted S-curve, a planted loss event, a planted double invention); metrics on toy populations.

### T-09 Chronicle hooks and viewer (Should)

- Add tech entries to the chronicle (I-09): first appearance, first widespread, independent invention, loss event, cultivation transition. Viewer: a technology panel (known techniques with prevalence bars, discovery places on a map overlay, field layer overlay) and a per-agent skill list in the inspector.

### T-10 Experiments and calibration (Must)

Calibrate defaults with E-T0 (innovation rate and base success) so that on the baseline world at least 70 percent of 20 seeds reach a level-3 technique within 20 generations, but fewer than 30 percent reach level 5 (so the space is neither trivial nor impossible). Then run E-T1 to E-T9 (Appendix B+).

### T-11 Material recombination, version 2 (Stretch, v2.0)

- **Goal.** Replace the hidden landscape by a more open system in which techniques are combinations of materials and properties.
- **Details.** Requires C-10 (materials) and K-01 (goods). Materials have property vectors (hardness, flexibility, flammability, weight). A tool is a combination of up to 3 materials plus a shaping action; a deterministic, seeded **property function** maps the combination to a utility vector (cutting, digging, carrying, burning). Agents try combinations, observe results and remember them. Compare discovery patterns with the landscape model. Tests: property function determinism and monotonic sanity checks; discovery statistics.

### Phase T gate

- [ ] Landscape generation valid and deterministic; the prerequisite invariant holds in every test.
- [ ] Across 20 seeds, discovery order differs between seeds (mean pairwise Kendall tau below 0.8) with the same landscape, showing order is not scripted.
- [ ] **Demographic test:** across a population-size sweep (at least five sizes, 10 seeds each), maximum technology level correlates positively with population size (Spearman above 0.5, p below 0.05), and small isolated populations (island mode) show more loss events than large connected ones.
- [ ] Ablation: transmission off gives lower maximum widespread level than transmission on (confirmatory seeds, X-11).
- [ ] Cultivation produces a measurable change in local carrying capacity, and overuse can cause a collapse in at least some seeds.
- [ ] Detectors label eras on real runs; chronicle entries exist.
- [ ] README claims limited to what these tests show. Tag `phase-T-done`.

### Placement options for Phase T

- **Default:** Phase T is v2.0 work after the July release.
- **Option for v1.0 (decision at checkpoint CP4, section 22):** a reduced **T-lite** replaces Phase G in Sprint 11. T-lite = T-01, T-02, T-03, T-04, T-05, T-06 (without the active limit), T-08 metrics, plus E-T0 and E-T2. It reuses the culture machinery from Phase F, so it costs about 1.5 sprints; D-07 and C-12 are then promoted to Must.

---

## 18. Phase K: Economy and property (v2.0)

**Objective.** Goods, exchange, ownership and inequality that arise from agent decisions. As elsewhere: no global price, no scripted market. **Prerequisites:** Phase E (relationships), Phase T (cultivation, storage), C-10 (materials), A-11 (pipeline).

### K-01 Goods and inventories (Must)

- **Details.** Goods: `FOOD_STORED`, `STONE`, `WOOD`, `FIBER` (and later `TOOL` items from Phase T v2). Each agent has a small inventory array with a carry capacity from the Storage technique and a strength trait. Stored food spoils at the storage rate. Gathering skill (a technique effect) scales yield; gathering costs time and energy.
- **Tests.** Inventory bounds; spoilage; capacity respected; conservation of goods between gather, carry, consume and drop.

### K-02 Subjective valuation (Must)

- **Details.** An agent values good `g` as `v_g = base_g * need_g / (1 + stock_g / scale_g)` where `need_g` depends on current hunger or planned use. Valuations differ across agents and change with stock, so prices are local and subjective.
- **Tests.** Valuation decreases with stock; is bounded; same inputs give the same output.

### K-03 Bilateral trade (Must)

- **Details.** Two agents within radius 2 with affinity or reputation above `trade_trust_threshold` may exchange `a` units of good X for `b` units of good Y when **both** valuations rise (`v_Y(buyer) * b > v_X(buyer) * a` and the mirror for the seller), with a small `transaction_cost` of energy. The exchange ratio is the midpoint of the two valuations. Trades update affinity and reputation (honest trade raises it). A cheat option (a trade that is not completed) is possible, which is what trust and reputation protect against.
- **Tests.** Both parties strictly better off by their own valuation; goods conserved except transaction costs; no trade below the trust threshold; cheating lowers reputation.

### K-04 Property and inheritance (Must)

- **Details.** A claim layer `claim_owner` on tiles (cultivated tiles, stores). A claim costs upkeep (0.05 energy per claimed tile per 100 ticks) and lapses when unpaid. Trespass is allowed but triggers a grievance in the owner’s relationship store. Defending a claim costs energy. On death, claims and goods pass by a configurable rule: `equal_to_children`, `eldest_child`, `to_group`, `lost`. Rules are cultural features, so groups can differ.
- **Tests.** Claim exclusivity; upkeep and lapse; inheritance conserves goods; each rule gives the expected recipients.

### K-05 Metrics (Must)

`gini_energy`, `gini_goods`, `trade_volume`, `trade_network_density`, `price_dispersion` (variance of exchange ratios per region), `specialization_index` (mean pairwise distance of skill vectors), `claim_fraction`, `inheritance_events`.

### K-06 Experiments (Must)

E-K1 trade on or off and specialization; E-K2 inheritance rule and inequality persistence across generations; E-K3 property on or off and cultivation intensity; E-K4 transport cost and price dispersion; E-K5 surplus and specialization (does a food surplus precede specialists).

### Phase K gate

- [ ] Inequality and some specialization appear without being coded, and drop when trade or property are disabled.
- [ ] Goods conservation tests pass in property tests.
- [ ] Tag `phase-K-done`.

---

## 19. Phase L: Conflict, alliances and institutions (v2.0)

**Objective.** Violence, defence, coalition and group rules that come from incentives. No scripted wars. **Prerequisites:** Phases E and F (relationships, groups), D-07, Phase K (something to fight over), Phase T weapon and defence effects (optional).

### L-01 Health and injury (Must)

- **Details.** Add a `health` need in `[0, 1]`: injuries reduce it, rest and food restore it slowly, zero health is death. Health affects speed and fighting strength. Disease (Phase M) will reuse it.
- **Tests.** Bounds, recovery rate, death at zero, effect on strength.

### L-02 Aggression and fighting (Must)

- **Details.** Traits `aggression` and `strength` (costly upkeep). An agent considers raiding a neighbour when its need is high and the expected gain exceeds the expected cost. Expected gain is the target’s visible resources (food carried or a cultivated tile). Expected cost is `p_loss * injury_cost`, where `p_loss` comes from comparing strength, health and support. A fight resolves stochastically: attacker win probability `s_a / (s_a + s_d)` with `s = strength * health * (1 + defence modifiers) * (1 + support)`. The loser takes injury damage; the winner takes the loot and smaller damage. Kin and strong ties reduce the willingness to attack (a cultural and genetic weight).
- **Tests.** Win probability formula; loot conservation; no attack on strong kin ties by default; injury bounds; deterministic given seed.

### L-03 Defence, alliance and retaliation (Must)

- **Details.** Allies within radius 4 join a fight with probability proportional to their affinity toward the defender, kin coefficient and reputation. Each agent keeps a **grievance** value per other agent in the relationship store (E-02) that increases after harm and decays slowly; high grievance raises the chance of retaliation and lowers sharing.
- **Tests.** Joining probability formula; grievance accumulation and decay; capacity bounds hold.

### L-04 Territory and borders (Should)

- **Details.** Analysis detects each group’s home range (convex hull of positions over the last 500 ticks). Behaviour: agents avoid stepping deep into another group’s range when their territoriality feature (F-03) is high, and fights are more likely there. Metrics: range area, overlap, border incidents.
- **Tests.** Hull computation, overlap measure, incident counting on scripted data.

### L-05 Prestige and leadership (Should)

- **Details.** Prestige of an agent = number of distinct agents who copied from it (cultural or technique learning) over the last 500 ticks, weighted by recency. Leader = highest prestige in a detected group. Followers have a movement bias toward the leader (a flocking term with weight `leader_follow`). The leader’s death or loss of prestige triggers a succession event in the chronicle.
- **Tests.** Prestige calculation on scripted copy events; bias magnitude; leader turnover detection.

### L-06 Institutions and roles (Should)

- **Details.** All **detected** from behaviour, none stored in the engine. Settlements: stable density clusters with cultivated fields or stores that persist for at least 2,000 ticks. Roles: cluster agents by their time budgets (fraction of time foraging, cultivating, trading, guarding, ritual) with k-means (k from 2 to 6 chosen by silhouette score). Group rules: norms with a measurable compliance rate (G-05).
- **Tests.** Planted-structure synthetic data are recovered; silhouette selection; settlement persistence logic.

### L-07 Truce and tribute (Stretch)

- **Details.** When mutual grievance between two groups is high and the cost of continued conflict exceeds a threshold, members may transfer a gift to end hostilities (reducing grievance). Measure truce events and their durability. Tests: transfer conservation, grievance reduction, detection of truces.

### L-08 Experiments (Must)

E-L1 scarcity and conflict frequency; E-L2 technology (weapons and storage) and conflict; E-L3 alliance size and conflict outcomes; E-L4 leadership and group cohesion; E-L5 institutions (norm enforcement) and resilience to drought.

### Phase L gate

- [ ] Group-level conflicts are detected (not scripted) in a majority of baseline seeds.
- [ ] Removing alliances or grievance memory changes conflict structure measurably.
- [ ] Tag `phase-L-done`.

---

## 20. Phase M: Disease and health shocks (v2.0)

**Objective.** Epidemics as an ecological and social pressure, with host and pathogen evolving. **Prerequisites:** E (contacts), L-01 (health), Phase T (medicine).

- **M-01 Pathogen model (Must).** Agent states susceptible, infected, recovered. Transmission probability per contact tick `beta * (1 - resistance)`, recovery after `duration` ticks, extra mortality `virulence`. Heritable `resistance` trait with upkeep cost and a fertility trade-off. Pathogen strains mutate: higher transmissibility trades off against virulence (a fixed trade-off curve in config). Tests: conservation of population states; basic reproduction number estimated on a static lattice matches the analytic value within tolerance; resistance cost applied.
- **M-02 Behavioural response (Should).** Avoidance of visibly sick agents as a cultural feature, and quarantine norms. Tests: avoidance reduces contact in a scripted scenario.
- **M-03 Interaction with other systems (Should).** Trade routes and density raise spread; medicine techniques reduce it; epidemics reduce population and can cause technology loss events.
- **M-04 Experiments.** E-M1 density and epidemic size; E-M2 trade and spread; E-M3 selection for resistance over generations; E-M4 epidemic-driven technology loss.
- **Gate.** Outbreak dynamics are plausible (rise, peak, decline) and resistance is selected for in at least 70 percent of seeds under repeated outbreaks. Tag `phase-M-done`.

---

## 21. Phase N: Signals and proto-language (v2.0)

**Objective.** Communication whose meaning is learned and shared, not built in. **Prerequisites:** E, F. A language model may appear only offline, to narrate results.

- **N-01 Signal channel (Must).** Agents emit a symbol from a small alphabet (default 8) when they perceive an event type (food found, danger, hungry, mate-ready). The mapping from event to symbol is a per-agent lexicon `lexicon[event] -> symbol`, learned and culturally inherited. Emitting costs a little energy and may attract competitors or predators. Receivers hold `interpretation[symbol] -> expected event` weights. Tests: lexicon bounds, emission costs, deterministic draws.
- **N-02 Learning by consequence (Must).** When a receiver acts on a signal and the outcome matches (food found), both sender and receiver strengthen the association; mismatches weaken it. A naming-game rule lets a new association spread through interaction (copying the speaker’s mapping with probability proportional to success). Tests: reinforcement dynamics, convergence on a toy two-agent case.
- **N-03 Honesty and deception (Should).** Agents can lie (a trait with a benefit when believed). Reputation (E-06) punishes liars. Tests: lying benefit and reputation cost; liar frequency under a scripted setup.
- **N-04 Metrics.** Mutual information between signals and events within a group, lexicon similarity inside versus between groups (dialect divergence), and the number of distinct stable symbols in use.
- **N-05 Experiments.** E-N1 group size and lexicon convergence; E-N2 isolation and dialect divergence; E-N3 deception and reputation.
- **Gate.** Groups converge on a shared lexicon (mutual information above a threshold calibrated against a shuffled control) and isolated groups diverge. Tag `phase-N-done`.

---

## 22. Revised scope, dependencies, checkpoints and calendar

### 22.1 What belongs to which release

| Release | Contents |
| --- | --- |
| **v1.0 (July 2027)** | Phases A to F, a short version of G or T-lite (one of them, decided at CP4), Phase H web platform, Phase I polish, Track X, and the v1.0 additions of section 16 (Musts always, Shoulds as slack allows) |
| **v2.0 (after the release gate)** | Phase T (full), then K, L, N, M, plus C-10, H-12, T-11. The order T, K, L, N, M follows their dependencies |

Placement season starts when the fourth year starts. Treat v2.0 as optional, lighter work (about 5 to 8 hours per week) done around placements. Everything needed to talk about the project in interviews is already in v1.0.

### 22.2 Dependency map

| Phase | Needs | Unlocks |
| --- | --- | --- |
| A (foundation) | none | everything |
| B (scale) | A | all later phases (speed) |
| C (ecology) | A, B | D, E, T |
| D (evolution) | C | E, T (D-07) |
| E (social) | D | F, K, L, M, N |
| F (culture) | E | G, T, N, group detection |
| G (belief, lite) | F | alternative to T-lite in v1.0 |
| T (technology) | F, D-07, C-12, C-09, C-11 | K (cultivation), L (weapons), M (medicine) |
| H (web) | A, B, interface layer H-01 | I |
| K (economy) | E, T, C-10 | L (loot, property) |
| L (conflict) | E, F, K, L-01 | institutions |
| M (disease) | E, L-01 | none |
| N (signals) | E, F | none |

### 22.3 Go or no-go checkpoints

At each checkpoint, spend 30 minutes with the gate checklist and write the decision in `docs/decisions.md`.

| Checkpoint | When | Question | If the answer is no |
| --- | --- | --- | --- |
| CP1 | End of Sprint 2 (17 Jan) | Is the Phase A gate met? | Spend Sprint 3 finishing A; shift every later sprint by one |
| CP2 | End of Sprint 5 (28 Feb) | Are the scale targets met (or justified by ADR)? | Decide B-06 (struct of arrays) now; cut Shoulds in C to fund it |
| CP3 | End of Sprint 7 (28 Mar) | Is the ecology calibrated (boom and bust, no collapse, memory test passes)? | Skip D-06 and C-09 and C-12 unless T-lite is chosen; spend Sprint 8 on calibration |
| CP4 | End of Sprint 10 (9 May) | **Choose Sprint 11 content: Phase G or T-lite.** | See the decision rule below |
| CP5 | End of Sprint 12 (6 Jun) | Does the web MVP stream agents end to end? | Cut analytics pages and replay; keep demo mode |
| CP6 | End of Sprint 13 (20 Jun) | Feature freeze: is the frontend usable? | Freeze anyway; July is bug fixing and documentation only |

**Decision rule for CP4.** Choose **T-lite** if D-07 and C-12 are done and Phase F’s social learning passed its gate with margin (the Axelrod replication and at least one persistent-group result). Technology reuses culture machinery, produces measurable effects on the world and strengthens the word “civilization”. Choose **Phase G** if time was lost earlier, because it is smaller and has fewer prerequisites. Either way, the other one becomes the first v2.0 task.

### 22.4 Calendar changes for v1.0

- Sprint 2 adds A-11 and A-12 (about 10 hours; they replace part of the planned A-08 and A-10 work, so do those two tasks lightly).
- Sprint 6 adds C-13 (3 hours) and Sprint 7 adds X-11 (4 hours).
- Sprint 11 holds G or T-lite plus H-01 and H-02.
- Should additions use whatever slack remains, in the table order of section 16.

### 22.5 v2.0 outline (indicative)

| Block | Content | Sprints |
| --- | --- | --- |
| V2-1 | The other of G or T-lite, then the rest of Phase T (T-07, T-09, T-10), including E-T experiments | 3 |
| V2-2 | C-10 materials, Phase K economy and property | 3 |
| V2-3 | Phase L conflict, alliances, institutions | 3 |
| V2-4 | Phase N signals, Phase M disease | 3 |
| V2-5 | H-12 forking, T-11 material recombination, performance round 2 (Numba or Rust if profiling demands it) | 2 |

---

## 23. Second review additions: tasks and cross-cutting policies

A second review looked for what a reader, a reviewer or a future maintainer would still miss. It found missing repository process, schema evolution, movement around barriers, speciation analysis, viewer usability, security, accessibility, test quality, learning support and portfolio material. Tasks are below; the policies they rely on are in 23.2. Nothing here changes the fixed v1.0 plan except the Musts and Shoulds named in the table.

### 23.1 Tasks

| ID | Task | Tier | Version | When |
| --- | --- | --- | --- | --- |
| A-13 | Repository hygiene and agent context (`AGENTS.md`) | Should, but do it first | v1.0 | Sprint 1 |
| A-14 | Schema migration framework | Should | v1.0 | Sprint 2 |
| C-14 | Pathfinding around barriers | Should (Must if C-09 is built) | v1.0 | Sprint 7 |
| D-09 | Population structure and speciation detection | Should | v1.0 | Sprint 8 |
| H-13 | Viewer power features | Should | v1.0 | Sprint 13 |
| H-14 | Public security hardening | Must before the site goes public | v1.0 | Sprint 12 to 14 |
| I-11 | Media kit (GIFs, timelapse, plots) | Should | v1.0 | Sprint 14 |
| I-12 | Scaling-out design note | Should | v1.0 | July buffer |
| I-13 | ODD model description and generated config reference | Should | v1.0 | July buffer |
| I-14 | Portfolio write-up and demo video | Should | v1.0 | July buffer |
| O | Fauna and trophic dynamics (section 24) | Stretch | v2.0 | after release |
| Parking lot | Unscheduled ideas with promotion rules (section 25) | none | none | continuous |

### A-13 Repository hygiene and agent context (Should, do first)

- **Goal.** Make every later session, human or AI, start from the same rules automatically.
- **Files.** `AGENTS.md` (template in Appendix Q) and a `CLAUDE.md` with the same content; `.github/ISSUE_TEMPLATE/task.md` (fields: ID, goal, files, tests, done when); `.github/pull_request_template.md` (the report format of 0.3 as a checklist); `.pre-commit-config.yaml` (ruff, whitespace fixes, a fast test subset); `.github/dependabot.yml`; `LICENSE` (MIT unless you choose otherwise); `CONTRIBUTING.md`; `.gitattributes` (`* text=auto`, golden files marked as text with LF); `.gitignore` (`.venv`, `results/`, `*.pyc`, `node_modules`, `crash_*.json.gz`); `docs/decisions.md` (checkpoint decisions); a GitHub project board with columns Backlog, Ready, In progress, Review, Done.
- **Details.** Create one issue per task ID from Appendix M, titled `A-02 RNG stream registry`, labelled by phase and tier. This turns the guide into a working backlog.
- **Tests.** A small test reads `AGENTS.md` and checks that it contains the test, lint and run commands and the non-negotiable rules; a test checks that issue templates exist.
- **Done when.** A fresh AI session given only the repository and the words “do task A-02” follows the rules without being reminded.

### A-14 Schema migration framework (Should)

- **Goal.** Old snapshots, stored results and recorded demos keep working after the code changes.
- **Files.** `src/eidolon/persistence/migrations.py`, `tests/fixtures/snapshots/`, `tests/persistence/test_migrations.py`.
- **Details.** A registry decorator `@migration(from_version=1, to_version=2)` registers a function that transforms the stored dictionary. `load_snapshot` reads `schema_version` and applies migrations in order until the current version. The same pattern covers `config_version` (config files) and `protocol_version` (recorded web frame files). Each bump of a version requires a new fixture file produced by the **previous** release and a migration test. Unknown newer versions raise a clear error that names the versions.
- **Tests.** Each fixture loads and runs one tick after migration; migration chain from the oldest fixture to the current version; migrations are pure functions (input not mutated); newer-than-known version is rejected.

### C-14 Pathfinding around barriers (Should; Must if C-09 is built)

- **Goal.** Rivers, lakes and mountains must not trap agents that move greedily toward a target.
- **Files.** `src/eidolon/ai/pathfinding.py`, `world/regions.py`.
- **Details.**
  - **Connected regions.** Label connected land components once per world (BFS over passable tiles, with fords counted as passable). A target in a different component is unreachable and is ignored by the decision system, which prevents endless attempts to cross water.
  - **Local planning.** When the straight step toward a target is blocked or the path cost estimate is much higher than distance, plan with A\* over the movement cost layer (C-04) with 8-connected moves, a cap of `max_expansions = 300` and deterministic tie-breaking (lowest cost, then row, then column). The agent stores the next 5 waypoints and re-plans only when blocked, when its target changes or when a waypoint is occupied.
  - **Budget.** At most `plans_per_tick_fraction = 0.02` of agents plan in a tick, chosen by `agent_id % 50 == tick % 50`, so planning never dominates the tick (see the 10 percent system budget in Appendix I).
- **Tests.** A\* cost equals a reference Dijkstra on random grids; unreachable detection matches component labels; expansions cap respected; tie-breaking deterministic; cache invalidation when blocked; planning budget never exceeded; agents on an island never attempt to reach the mainland.

### D-09 Population structure and speciation detection (Should)

- **Files.** `src/eidolon/analysis/population_structure.py`.
- **Details.** For regional subpopulations (island mode or detected groups) compute **Q\_ST**, the quantitative-trait analogue of F\_ST: `Q_ST = var_between / (var_between + 2 * var_within)` per trait. Cluster a sample of 1,000 genomes with DBSCAN (analysis extra). Compute a **mating isolation index**: the observed fraction of matings between clusters divided by the fraction expected under random mating. Report an **incipient species** only when Q\_ST above 0.3 and the isolation index below 0.5 both persist for at least 5 generations. Use the careful word “incipient”, never “new species”.
- **Tests.** Synthetic populations with planted clusters recover the planted Q\_ST and isolation; no false detection in a well-mixed control; persistence logic on scripted histories.
- **Experiments.** E-D9 (island isolation and divergence, pairs with E-C7) and E-D10 (mate preference as a cultural feature and reproductive isolation).

### H-13 Viewer power features (Should)

- **Details.** Agent search and filters (oldest, most offspring, hungriest, by detected group, by technique, by trait range), a follow camera, side-by-side comparison of two agents, bookmarks for places and ticks, export of the current view as an image, a keyboard shortcut overlay, overlay legends, a minimap, a colour-blind-safe palette switch (P-8) and a performance HUD (frame time, ticks per second, agent count). Implement in the Pygame viewer first, then reuse the same specifications for the web app.
- **Tests.** Filters return the expected agents on fixtures; follow camera tracks a moving agent; palettes meet the contrast and distinguishability checks of P-8; shortcut table has no duplicate keys.

### H-14 Public security hardening (Must before the site is public)

- Complete the checklist in P-7 and record each item as done, not applicable or deferred with a reason in `docs/security.md`. Add a script that opens many WebSockets and oversized requests to confirm that limits hold.
- **Tests.** Each checklist item has an automated test where possible (CORS, validation `extra=forbid`, token required for commands, rate limits, size limits, backpressure).

### I-11 Media kit (Should)

- **Details.** `scripts/make_media.py --seed 42 --config configs/showcase.toml` renders frames offscreen (`SDL_VIDEODRIVER=dummy`) every N ticks and writes a README hero GIF (under 8 MB), a 60-second timelapse MP4 and PNG plots. Everything is reproducible from the seed and the commit.
- **Tests.** The script runs on a tiny config and produces non-empty files; frame count equals the expected value; same seed gives the same first frame bytes.

### I-12 Scaling-out design note (Should)

- **Details.** `docs/scaling-design.md`: how the engine could run 100,000 agents or many simultaneous users. Cover: sharding **simulations** across workers (already in the plan); spatial domain decomposition of a **single** world into tiles with halo cells and ordered exchange to keep determinism; where a compiled core (Numba or Rust) helps; what does not scale and why (all-pairs interactions, global metrics each tick); why the project avoids microservices. Back each claim with a measurement or a stated assumption. This is interview material, not code.
- **Done when.** The note references at least three measured numbers from `docs/benchmarks.md`.

### I-13 ODD model description and generated config reference (Should)

- **Goal.** Document the model in the standard format used for agent-based models (the ODD protocol), so a reader can reproduce it without reading code.
- **Details.** `docs/odd.md` with sections: Purpose and patterns; Entities, state variables and scales; Process overview and scheduling (the tick pipeline); Design concepts (emergence, adaptation, objectives, learning, prediction, sensing, interaction, stochasticity, collectives, observation); Initialization; Input data; Submodels (one per system, with equations and parameters). A script `scripts/gen_config_docs.py` generates `docs/config-reference.md` from the config dataclasses (name, type, default, range, one-line meaning from a docstring).
- **Tests.** A test regenerates the reference and fails if the committed file is out of date; a test fails if any config field lacks a docstring; a test fails if a registered system is not mentioned in `docs/odd.md`.

### I-14 Portfolio write-up and demo video (Should)

- **Details.** A blog post of 1,500 to 2,500 words titled around what you learned (sections: the problem, the architecture, three hardest bugs, the scaling story with numbers, what emerged and what did not, honest limitations), a 2-minute demo video, a short LinkedIn post, repository polish (About text, topics, pinned repository, releases with notes), and a one-page project summary for recruiters. Use only measured numbers and the honest wording of Appendix L.
- **Done when.** Someone who has never heard of the project understands in 2 minutes what it is, why it is hard and what you built.

### 23.2 Cross-cutting policies

These policies apply to every phase. A review (human or AI) should be able to check each one with a yes or no.

#### P-1 Cross-platform determinism

- **Allowed in simulation-affecting code:** Python floats and NumPy `float64` or integer elementwise operations (add, multiply, minimum, maximum, comparisons), and integer counts.
- **Not allowed in simulation-affecting code:** `np.sum`, `np.mean` and similar reductions on floats whose result feeds back into decisions (use integer counts or `math.fsum`); `np.dot`, `matmul` and `einsum` on floats (the math library behind them differs by processor and operating system); the global `np.random` or `random` module; sorting float keys without a deterministic tie-breaker; iterating sets or dictionaries keyed by object identity; any use of time.
- **Allowed in metrics and analysis** (their results never feed back into the simulation).
- **Random numbers.** Use only `random()` and `getrandbits()` from `random.Random` streams, and write your own helpers (`rand_int`, `rand_choice`, `shuffle` as Fisher-Yates, `gauss` via Box-Muller) in `core/rng.py`. The standard library has changed the algorithms behind `randrange`, `shuffle` and `choice` between Python versions, so relying on them risks different results on different Python versions. Test the helpers against stored vectors.
- **Exception.** Neural brains (D-06) use float32 matrix products; such runs are compared statistically, not by digest, and their manifest says `deterministic_across_platforms: false`.
- **CI.** Digests from the golden runs on Ubuntu and Windows, on Python 3.11 and 3.12, must be identical (experiment E-B2).

#### P-2 Errors and logging

- Typed exceptions: `EidolonError` (base), `ConfigError`, `SnapshotError`, `InvariantViolation`, `ExperimentError`. No bare `except`, and no catching `Exception` without re-raising or logging with a reason.
- No `print` in `src/eidolon` outside command-line modules. Use `logging` with module-level loggers. The engine logs lifecycle events at INFO and anomalies at WARNING; per-tick logging only at DEBUG.
- The web layer logs JSON lines with a simulation ID and a request ID; never log personal data.
- User-facing errors state what happened, which value was wrong and how to fix it.

#### P-3 Dependencies and extras

- Core dependencies: `numpy` and the Perlin noise library (or its replacement per A-07). Everything else is an optional extra in `pyproject.toml`: `viewer` (pygame), `analysis` (scipy, matplotlib, networkx, scikit-learn), `web` (fastapi, uvicorn, sqlalchemy, alembic, redis, pydantic), `bench` (psutil), `dev` (pytest, pytest-cov, hypothesis, ruff, mypy, fakeredis, httpx, pytest-asyncio). Moving `pygame` from the core list to `viewer` keeps the web worker image small; update the README and CI commands in the same change.
- A new dependency needs a short ADR: purpose, size, licence, maintenance status, alternative considered.
- Lock versions (`uv.lock` or a pinned requirements file), update weekly with Dependabot, and run `pip-audit` in CI.

#### P-4 Naming and units

- Names carry units or ranges: `_ticks`, `_per_tick`, `_probability` (0 to 1), `_fraction` (0 to 1), `_years`. No unexplained abbreviations in public names. Enum members upper case. One concept, one name across code, config and documentation (the glossary is authoritative).
- Every config field has a docstring; `docs/config-reference.md` is generated from them (I-13).

#### P-5 Data management

- `results/` is git-ignored except small summaries. Snapshots, frame recordings and large result sets go to GitHub release assets or object storage with a SHA-256 manifest.
- The shipped demo recording stays under 20 MB (compressed) in `apps/web/public/demo/`.
- Every result folder has a manifest with the commit hash, seeds and overrides (X-01). Exploratory runs older than 30 days may be deleted; confirmatory results are kept.

#### P-6 Versioning and releases

- Semantic versioning for the package; separate integers for `schema_version` (snapshots), `config_version` and `protocol_version` (web frames), each with migrations (A-14).
- Phase tags (`phase-A-done`), pre-release tags (`v0.x`) and `v1.0.0`. `CHANGELOG.md` in Keep a Changelog format.
- Release checklist: tests green on both operating systems; benchmarks refreshed; docs and ODD updated; demo smoke test passes; tag; GitHub release with notes and assets.

#### P-7 Security checklist for the public site

- HTTPS only; CORS allow-list limited to the frontend origin; WebSocket origin check.
- Strict Pydantic models with `extra='forbid'`; bounds on every number; limits on request size and message size; timeouts.
- Quotas: agents, world size, total ticks, wall-clock runtime and concurrent simulations per client; rate limits per address on creation and on commands.
- **Per-simulation signed tokens** (HMAC) required for the WebSocket and for command endpoints, so one visitor cannot control another visitor’s simulation.
- No file paths, code or arbitrary configuration keys from clients.
- Secrets only in environment variables; `.env.example` committed, `.env` never.
- Backpressure: slow clients lose frames (the next keyframe resyncs them); never buffer without limit.
- Admin endpoints protected by a token and not linked from the site.
- Security headers (content security policy, `X-Content-Type-Options`); dependency audit; automatic cleanup of idle and expired simulations.
- Privacy: anonymous sessions, no personal data stored; say so on the site.

#### P-8 Accessibility and usability

- Colour-blind-safe palettes (checked against simulated protanopia and deuteranopia), text contrast of at least 4.5 to 1, and **never colour alone**: sex, status and group are also encoded by shape, outline or pattern.
- Full keyboard operation of controls; visible focus; labels for screen readers on controls.
- Respect `prefers-reduced-motion` (turn off interpolation and particle effects).
- Responsive layout down to a phone width for the web analytics pages; the world canvas stays usable with touch pan and pinch zoom.
- Tests: palette contrast and distinguishability computed in a unit test; Playwright keyboard-only flow.

#### P-9 Test quality gates

- Coverage thresholds in CI (see section 2). Branch coverage is reported but the threshold applies to lines until the suite matures.
- **Mutation testing** (`mutmut` or a similar tool) weekly on `core/`, `agents/` and `systems/social/`, target at least 70 percent of mutants killed; every surviving mutant is either killed by a new test or recorded as equivalent. This is the strongest evidence that tests really check behaviour.
- Every bug fix adds a regression test named `test_regression_<issue>`.
- Flaky tests: tag `flaky` is allowed for at most 7 days and must have an issue; no test may depend on wall-clock time, test order or network.
- Runtime budgets: default suite under 90 seconds; nightly suite under 30 minutes.
- **Cross-language contract tests:** Python writes protocol vectors (`tests/vectors/protocol/*`), the TypeScript tests decode them and compare, and the other direction for commands.
- **Visual regression:** golden PNGs for three viewer scenes rendered headless, tolerance 1 percent.
- Property-based tests cover every serializer and every conservation law (energy, goods, population states).

#### P-10 Documentation standard

- Architecture documentation uses a context, container and component breakdown (the C4 idea) with drawn diagrams; the diagrams in this guide are the starting point.
- API documentation is generated from the FastAPI OpenAPI description; configuration reference is generated; results pages are generated by reports.
- Every module starts with a docstring stating purpose, inputs, outputs and invariants.
- Documentation checks in CI: links resolve, generated files are current, every system appears in the ODD.

#### P-11 Definition of ready for a task

A task may start only if it has: an ID and a one-line goal; the files it touches; the tests it must add; its prerequisites already done; a config flag name and a metric name (for mechanisms); an estimate of at most 8 hours (split larger tasks); and a note of the main risk. Tasks without these go back to the backlog.

### 23.3 Additional planned ADRs

027 Pathfinding and region labelling. 028 Cross-platform determinism and RNG helper functions. 029 Dependency extras and the packaging layout. 030 Species and occupancy for fauna (v2.0). 031 Speciation detection criteria. 032 Security model for the public site.

---

## 24. Phase O: Fauna and trophic dynamics (v2.0)

**Objective.** Other species that eat, are eaten, compete and can be hunted or tamed, so that food chains and trophic cascades arise and technology (hunting, herding) has more to act on. **Prerequisites:** A-11 (pipeline), B-06 (agent storage), C-05 (memory), D-01 (trait registry), Phase T (hunting and domestication effects), C-11 (overuse feedback).

### O-01 Species registry and shared world (Must)

- **Details.** A `Species` specification (name, diet, size, speed, trait subset from the registry, reproduction parameters, colour) and one agent store per species. The occupancy grid gains a `species` layer. Decision recorded in ADR-030: either keep one animal per tile (simple, consistent with agents) or allow herds of up to N animals per tile (cheaper at scale, more complex rules). Choose after benchmarking 5,000 animals plus 5,000 agents.
- **Tests.** Occupancy consistency across species; species-specific traits flow through the registry; adding a species by configuration alone works; invariants include both stores.

### O-02 Herbivores (Must)

- **Details.** Herbivores eat flora with their own efficiency, move toward food with a cohesion term (flocking), reproduce and die by the same rules as agents with species parameters. Their grazing feeds the overuse system (C-11).
- **Tests.** Energy conservation; herd cohesion bounded; population regulated by flora; flag off means no animals and unchanged digests.

### O-03 Predators (Must)

- **Details.** Predators hunt herbivores, and agents when hungry and when expected gain exceeds expected injury. Pursuit succeeds with probability based on speed difference and terrain cost. Satiation lowers hunting drive. Territory emerges from home range memory (C-05).
- **Tests.** Capture probability formula; satiation; predators starve without prey; no capture across barriers.

### O-04 Hunting by agents (Should)

- **Details.** Meat is a new food type with high energy per unit and spoilage. Hunting success depends on tools (Weapons effect in T-02), skill and **group size** (cooperative bonus with diminishing returns), so group hunting can be selected for without being scripted.
- **Tests.** Success formula; meat conservation and spoilage; cooperative bonus bounded.

### O-05 Fear and avoidance (Should)

- **Details.** Agents perceive predators within vision, flee when the perceived threat exceeds a threshold and can alert neighbours (a signal in Phase N when present). Defence by allies reuses L-03.
- **Tests.** Flee decision threshold; alert propagation bounded; deaths by predation logged as events.

### O-06 Domestication (Stretch)

- **Details.** A technique with a Husbandry effect lets agents tame herbivores that stay near them: tamed animals flee less and yield food over time at an upkeep cost to the keeper (feeding). Tamed herds can be claimed as property (K-04) and inherited. Nothing is scripted: taming is an action with a success probability that depends on skill and animal temperament (a heritable animal trait).
- **Tests.** Taming probability; upkeep accounting; claim and inheritance conservation of animals.

### O-07 Validation (Must)

- **Details.** On a small controlled world with only flora, herbivores and predators, verify the classic predator-prey pattern: oscillations with the predator peak lagging the prey peak (cross-correlation maximum at a positive lag), and the paradox of enrichment (raising flora growth destabilises the cycle). These are replication checks of the mechanism, not claims about the real world.
- **Tests.** Statistical tests over 20 seeds; recorded plots.

### O-08 Experiments (Must)

E-O1 predator-prey cycles; E-O2 enrichment and stability; E-O3 predator removal and overgrazing (trophic cascade); E-O4 hunting technology versus gathering technology; E-O5 domestication and settlement.

### Phase O gate

- [ ] Cycles reproduced in the controlled world.
- [ ] Predator removal increases overgrazing in a majority of seeds.
- [ ] Per-system performance budget respected with both stores at 5,000 individuals.
- [ ] Tag `phase-O-done`.

---

## 25. Parking lot: ideas that are not scheduled

Ideas worth keeping, without committing to them. Nothing here may be started before it has been **promoted** by writing a one-page proposal with: the hypothesis, the mechanism with a cost and a benefit, the metric that will show it, the prerequisite phases, a test sketch and an hour estimate. Then it enters the backlog as a task or phase.

| Idea | What it would add | Needs |
| --- | --- | --- |
| Evolution of ageing | Heritable senescence and a trade-off between early reproduction and long life | D-01, D-07 |
| Richer genetics | Linked traits, pleiotropy, gene duplication, mutation types beyond Gaussian | D-01 |
| Epigenetic and developmental effects | Environment-dependent trait expression in early life | D-07 |
| Slow climate change | Temperature and moisture drifting over centuries, forcing adaptation and migration | C-02 |
| Desire paths | Trails that form where many agents walk and then lower the movement cost there (emergent roads) | C-04, B-03 |
| Structures | Built shelters, storage and walls as persistent world objects with upkeep | K, T |
| External memory | Records or artefacts that hold knowledge outside agents and reduce technology loss | T |
| Money | A commodity that agents come to accept in trade, detected rather than defined | K |
| Kinship and marriage rules | Cultural rules about who may mate, measured against inbreeding and alliance effects | F, L |
| Demographic transition | Falling birth rates as parental investment and technology rise | D-07, T |
| Cultural group selection | Competition between groups with different norms | F, L |
| Law and punishment systems | Codified sanctions beyond individual punishment | L |
| Costly signalling and art | Decoration and display as signals of quality | F, N |
| Seasonal migration | Predictable movement along gradients | C, memory |
| Sea travel and exploration | Crossing water with a technique, contact between islands | C-09, T |
| Possession mode | The observer controls one agent for a moment, then releases it | H-11 |
| Mod support | Loading additional systems from plugins | A-11 |
| Multi-world interaction | Two worlds exchanging migrants | H-12 |

---

## Appendix A: Test catalog (every part must be covered)

Coverage is not enough by itself; each row lists what the tests must prove. A module with no row here is not allowed to exist without adding one.

| Package or area | Required tests |
| --- | --- |
| `config` | Defaults valid; each field rejects out-of-range, NaN and infinite values; cross-field consistency; TOML load; override paths; every new dataclass has tests |
| `core/rng` | Stream independence; adding a stream does not change others; reproducibility; checkpoint restore |
| `core/simulation` | Tick order; determinism; goldens; step counts; invariants (unique IDs, no overlapping agents, food bounds, non-negative energy) over long runs |
| `core/food_system` and `flora_lifecycle` | Growth formula; spread probability statistics; death formula; equilibrium; vectorized equals reference |
| `core/events` | One event per occurrence; ring buffer; sink output; aggregation |
| `core/digest` | Stable under repeated runs; sensitive to any field change |
| `world` (`fields`, `occupancy`, `climate`, `terrain cost`) | Array and view agreement; occupancy equals rebuilt index; seasons periodicity; drought recovery; cost layer formula |
| `generation` | Noise determinism; biome thresholds; flora and decoration rules; cached world equals fresh |
| `agents` (needs, mortality, phenotype, traits, memory, culture) | Rates; bounds; inheritance and mutation properties; memory bounds and decay; culture invariants |
| `agents/reproduction` | Eligibility; pairing without duplicates; costs; cooldown; lineage identity |
| `ai` (perception, decision, utility) | Vectorized equals scalar reference; tie-breaking; memory-guided movement; terrain-aware choice |
| `systems/social` | Neighbour queries; relationship bounds and decay; sharing conservation; kin coefficients; gossip bounds; learning rules |
| `systems/belief` | Triggers; reinforcement; transmission; ritual bonus windows; punishment accounting |
| `analysis` | Lineage metrics on synthetic trees; group detection on planted partitions; ritual classifier on hand-built cases |
| `persistence` | Snapshot round trip; schema version rejection; corrupt file errors; digest equality after restore |
| `experiments` | Overrides allow-list; runner failure isolation; parallel equals serial; sweep expansion; statistics on known distributions; report generation; verify command |
| `interface` | Session state machine; command idempotency; snapshot view contents; process control |
| `rendering` | Camera; culling; LOD; chunk invalidation; ASCII mode; frame time budget (headless) |
| `benchmarks` | Harness output validity; perf regression gate |
| `apps/api` | Validation; endpoints; WebSocket; schema parity with config; limits and quotas |
| `apps/worker` | Lease logic; duplicate command handling; crash recovery; graceful shutdown |
| `apps/web` | Frame decoding; interpolation; store; forms; Playwright smoke flow |
| Cross-cutting | Determinism across OS in CI; no engine import of pygame, fastapi, redis or sqlalchemy (an import-linter or AST test); no `tribe`, `group_id` or `religion` fields on engine entities |

Test hygiene rules: small worlds in unit tests (16 by 16 or 32 by 32); fixtures in `tests/conftest.py` (`tiny_world`, `seeded_sim`, `agent_factory`); no test depends on the wall clock; no test depends on another test’s side effects; each statistical test uses at least 10 fixed seeds and states its expected direction.

## Appendix B: Experiment catalog

Each experiment file states **hypothesis**, **prediction**, **config overrides**, **metrics** and **seeds** in its docstring. The prediction is written before the first run and kept in version control.

| ID | Phase | Question | Variable | Primary metrics | Expected |
| --- | --- | --- | --- | --- | --- |
| E-B1 | B | How does speed scale with agents? | N from 200 to 10,000 | ticks per second, memory | Near-linear time growth after optimization |
| E-B2 | B | Is the engine deterministic across operating systems? | Windows vs Linux | state digest | Identical digests |
| E-C1 | C | Do seasons create population cycles? | seasons on or off | population autocorrelation at one year | Cycle appears when on |
| E-C2 | C | How does flora death rate change carrying capacity? | death probability sweep | flora count, population | More death, fewer agents |
| E-C3 | C | How does spread probability change coverage? | spread 0.001 to 0.05 | flora coverage, bare land | Higher spread, higher coverage, saturating |
| E-C4 | C | How do droughts affect stability? | drought frequency sweep | population variance, extinctions | More droughts, more variance |
| E-C5 | C | Does memory help? | memory on or off | lifespan, population | Memory helps under seasons |
| E-C6 | C | Does terrain cost shape settlement? | cost on or off | mean elevation of agents, density map | Agents cluster in cheap terrain |
| E-D1 | D | Which way does vision evolve under scarcity? | food regime | mean vision over time | Direction depends on patchiness; predict first |
| E-D2 | D | Is observed trait change really selection? | neutral culling control | trait drift variance | Control drifts only |
| E-D3 | D | What does mutation rate do? | mutation sweep | diversity, adaptation speed | Diversity up; adaptation peaks mid-range |
| E-D4 | D | Does population track food? | capacity halved | equilibrium population | About half |
| E-D5 | D | Founder effect | founding size | between-replicate divergence | Smaller founders diverge more |
| E-D6 | D | Do trade-offs bound the trait space? | none (observe) | trait scatter vs frontier | Survivors near a frontier |
| E-E1 | E | Does kin selection follow Hamilton’s rule? | benefit to cost ratio | generosity, sharing to kin | Sharing grows when r times b exceeds c |
| E-E2 | E | Does reciprocity sustain cooperation? | reciprocity on or off | share rate over generations | Collapse without it |
| E-E3 | E | Can cheaters invade? | initial cheater fraction | cheater fraction | Depends on reputation and gossip |
| E-E4 | E | Does gossip help? | gossip on or off | cheater success, cooperation | Gossip suppresses cheaters |
| E-E5 | E | Does scarcity change cooperation? | food level | share rate | Non-monotonic; record |
| E-E6 | E | Does density matter? | population density | relationship count, cooperation | Higher density, more ties |
| E-F1 | F | Does social learning create regional cultures? | learning on or off | regional similarity, diversity | Regions appear only when on |
| E-F2 | F | Which learning bias spreads fastest? | five biases | trait spread time | Compare, no prior |
| E-F3 | F | Do tags create in-group preference? | tag bias sweep | within vs between sharing | Gap grows with bias |
| E-F4 | F | What does copy error do? | error 0 to 0.1 | diversity, persistence | More error, more diversity, less coherence |
| E-F5 | F | Does contact radius change cultural domains? | radius sweep | domain count | Larger radius, fewer domains |
| E-F6 | F | Population size and drift | N sweep | variant loss rate | Smaller N loses variants faster |
| E-F7 | F | Do culture-linked sharing norms help groups survive? | norm linkage on or off | group lifetime, survival through droughts | Linked norms help |
| E-G1 | G | Does ritual trust drive practice? | trust bonus sweep including 0 | belief prevalence | Practice vanishes at 0 |
| E-G2 | G | How costly can ritual be? | action cost sweep | prevalence | Declines with cost; benefit threshold |
| E-G3 | G | Role of exploration | exploration sweep | belief diversity | Higher exploration, more variants |
| E-G4 | G | Does transmission matter? | transmission on or off | prevalence, persistence | Persistence needs transmission |
| E-G5 | G | Do droughts promote practice? | drought frequency | prevalence | Possibly; record |
| E-X1 | I | Full ablation matrix | one mechanism off at a time | all primary metrics | Report effect sizes |

## Appendix C: Planned configuration additions

| Dataclass | Key fields (defaults) | Phase |
| --- | --- | --- |
| `PopulationConfig` (extend) | `initial_agent_count=None` | B |
| `FloraLifecycleConfig` | `enabled=False`, `base_death_probability=0.0002`, `unsuitability_multiplier=5.0` | C |
| `SeasonConfig` | `enabled=False`, `year_length_ticks=400`, `temperature_amplitude=0.15`, `moisture_amplitude=0.10`, `growth_modulation=0.5` | C |
| `ClimateEventConfig` | `enabled=False`, `mean_interval_years=4`, `radius_range=(8, 25)`, `strength_range=(0.2, 0.4)`, `duration_range=(50, 200)` | C |
| `MovementCostConfig` | `enabled=False`, `base_move_cost=0.1`, `slope_weight=4.0`, biome multipliers | C |
| `MemoryConfig` | `enabled=False`, `capacity=8`, `half_life=300`, `seek_hunger=30` | C |
| `TraitCostConfig` | `vision_cost_per_tile=0.01`, `efficiency_upkeep`, `memory_slot_cost` | D |
| `SocialConfig` | `enabled=False`, `interaction_radius=2`, `share_amount=5`, `transfer_efficiency=0.8`, `min_reserve=40`, `relationship_capacity=16`, `affinity_half_life=400` | E |
| `CultureConfig` | `enabled=False`, `features=8`, `values_per_feature=5`, `copy_error_rate=0.01`, `learning_rate`, `learning_bias`, `tag_bias=0.5` | F |
| `BeliefConfig` | `enabled=False`, `max_beliefs=5`, `exploration=0.02`, `alpha=0.1`, `beta=0.05`, `outcome_window=50`, `ritual_trust_bonus=0.05` | G |
| `NormConfig` | `enabled=False`, `punish_cost=2`, `punish_damage=6` | G |
| `AnalysisConfig` | `detect_interval=200`, `edge_threshold=0.15`, `min_group_size=5` | F |

## Appendix D: Planned ADR list

001 RNG stream registry. 002 Profiling results and optimization order. 003 Agent storage (objects versus arrays). 004 Snapshot format and versioning. 005 Process separation and snapshot view. 006 Seasonal climate model. 007 Memory design. 008 Trait registry. 009 Relationship store bounds and lazy decay. 010 Culture representation (discrete Axelrod features plus tag). 011 Group detection as analysis, not state. 012 Belief and ritual honesty criteria. 013 Wire protocol. 014 Worker leases and command idempotency. 015 Persistence write batching. 016 Deployment topology and cost.

## Appendix E: Risk register

| Risk | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- |
| Scale targets missed because of Python overhead | Medium | High | Early benchmark, struct-of-arrays decision in B-06, Numba as an ADR-gated fallback |
| Behaviour changes silently while refactoring | Medium | High | Golden digests, equivalence tests against stored reference implementations |
| Emergence does not appear | Medium | Medium | Ablations show mechanisms; tune pressure; honest write-up of negative results is still a strong result |
| Schedule slip | High | Medium | Tier system; Phases G and J cut first; web MVP protected |
| Web protocol too heavy at scale | Low | Medium | Delta frames, throttling, client interpolation, size tests |
| Hosting cost or cold starts | Medium | Medium | Always-on small instances, demo mode fallback, quotas |
| Burnout | Medium | High | Sprint cadence, finish gates, a scheduled rest week in March and May |
| AI-generated code drifts from the design | Medium | High | Section 0.1 rules, task cards, reports, review checklist (Appendix F) |
| Dependency trouble (`noise` on Linux, NumPy versions) | Medium | Low | CI on Linux from Sprint 1, ADR for replacement |

## Appendix F: Prompts and review checklist for working with AI agents

### F.1 Kickoff prompt (paste at the start of each session)

```
You are working on the Eidolon repository. Read docs/baseline.md, the Master Build
Guide section 0.1 (rules), and the task card I give you. Before editing anything:
1) run git status and python -m pytest -q and tell me the passing count,
2) open the files the task names and summarise what they actually contain,
3) list any mismatch between the guide and the code.
Then propose a short implementation plan and wait for my approval.
```

### F.2 Task prompt

```
Implement task <ID> from the Master Build Guide exactly as written. Follow the
rules in section 0.1. Add the tests listed in the task. Keep the default
behaviour unchanged unless the task says otherwise (feature flag off). When
finished, run the full test suite and give the report in the format of 0.3.
Do not start any other task.
```

### F.3 Review prompt (use a second session)

```
Review the diff for task <ID>. Check: determinism (no global random, no unordered
iteration), new config has validation and tests, tests cover each bullet in the
task card, performance claims have before and after numbers, docs and changelog
updated, no engine import of UI or web libraries, no overclaiming in text.
List problems by severity.
```

### F.4 Owner review checklist (do this yourself before merging)

- [ ] I can explain in two sentences what changed and why.
- [ ] Tests pass locally and in CI.
- [ ] Goldens unchanged, or an ADR explains why they changed.
- [ ] The feature has a flag, a metric, and at least one experiment.
- [ ] I ran the viewer and it still looks right.
- [ ] The changelog and docs mention it.

## Appendix G: Your first ten days (start here)

1. **Day 1.** Create a branch `task/A-01-baseline`. Run `python -m pytest -q --durations=15`. Create `docs/baseline.md` with the results. Check the README against the code.
2. **Day 2.** Start A-07 (CI) early so every later change is checked on Windows and Linux. Fix whatever Linux reveals (likely the `noise` package).
3. **Day 3 to 4.** A-02 and A-03: the RNG registry and the golden determinism tests. This is the foundation for everything else.
4. **Day 5 to 6.** A-04: snapshots to disk, with the round-trip tests.
5. **Day 7 to 8.** A-05 and A-06: event log and the headless CLI.
6. **Day 9 to 10.** A-08 to A-10: lint, placeholders, documentation skeleton, plus A-11 (system pipeline) and A-12 (invariants, crash dumps, fuzzing) in Sprint 2. Then tag `phase-A-done` if the gate passes, and start B-01.

## Appendix H: Glossary

- **Tick.** One simulation time step.
- **Golden test.** A test comparing a state digest to a stored value to detect any behaviour change.
- **State digest.** A hash of the complete simulation state.
- **Ablation.** Re-running the simulation with one mechanism switched off to measure its effect.
- **Replicate.** The same experiment with a different seed.
- **ADR.** Architecture decision record.
- **Snapshot.** A saved complete state, used for restore and replay.
- **Keyframe and delta.** A full state frame versus a frame with only the changes since the last one.
- **Lease.** A time-limited claim that lets exactly one worker run a simulation.
- **Affinity.** A learned liking between two agents. **Reputation:** what others have observed about an agent’s behaviour.
- **Tag.** A visible arbitrary marker used as an identity signal.
- **Ritual-like practice.** A costly shared behaviour that meets the criteria in G-06.

---

## Appendix I: Additional tests for sections 16 to 21

The Phase A gate also requires A-11 and A-12 (pipeline migration with unchanged digests, invariant checker, crash dump replay, fuzz test). Each row extends the catalog of Appendix A.

| Package or area | Required tests |
| --- | --- |
| `core/system`, `core/pipeline` | Order equals `TICK_ORDER`; disabled systems never run and draw no random numbers; per-system state in snapshots; duplicate registration rejected; golden digests unchanged by the migration |
| `core/invariants` | One failing test per invariant using a deliberately corrupted state; crash dump round trip; replay reproduces the failing tick |
| `tests/fuzz`, `tests/soak` | Random valid configs run without NaN or crash; 200,000 tick soak with bounded memory growth |
| `generation/hydrology` | Acyclic flow; accumulation conservation; land component counts for island modes; fords; determinism |
| `systems/overuse`, `thermal` | Formulas, bounds, recovery, buffers and trait effects, off equals old digests |
| `systems/life_history` | Energy conservation with stated loss; following; orphan multiplier; investment trade-off; off equals old digests |
| `systems/tech` (landscape, knowledge, discovery, transmission, effects, cultivation) | Acyclic landscape; prerequisite invariant under births, deaths and learning; adjacent-possible only; discovery and learning rates match formulas; copy loss lowers skill; caps and costs; fields and soil fertility; slot reuse; off means no code path |
| `analysis/tech` | Era, loss, independent invention and S-curve detectors on scripted histories |
| `systems/economy` | Goods conservation; both parties gain in every trade; claim exclusivity; inheritance conservation for each rule |
| `systems/conflict` | Win probability; loot conservation; alliance joining probability; grievance decay; health bounds |
| `systems/disease` | Population state conservation; R0 on a lattice; resistance cost; strain trade-off curve |
| `systems/signals` | Lexicon bounds; reinforcement convergence; deception cost; mutual information on toy data |
| `interface/interventions` | Replay with the intervention log equals the original digest; whitelist; quotas; logging |
| `analysis/chronicle` | Detector outputs on scripted logs; template text; deterministic ordering; biographies |
| `experiments` additions | Latin hypercube coverage; sensitivity ranking on a synthetic model; optimizer on a known function; Holm correction; prediction gating; seed set disjointness; index build; container smoke |
| notebooks | All notebooks execute without errors in CI |

A per-system performance budget applies: **no single system may take more than 10 percent of tick time at 5,000 agents** without an ADR, checked by the benchmark harness (B-01) and the perf gate (B-11).

## Appendix J: Additional experiments

| ID | Phase | Question | Variable | Expected |
| --- | --- | --- | --- | --- |
| E-C7 | C-09 | Does isolation produce divergence? | archipelago versus pangaea | Trait and culture divergence between islands exceeds that within connected land |
| E-C8 | C-11 | Can overuse cause collapse? | overgraze loss rates | Cycles of collapse and recovery at high loss |
| E-C9 | C-11 | Does overuse drive migration waves? | overuse on or off | Centroid shifts after local collapse |
| E-D7 | D-07 | Quality versus quantity | parental investment under scarcity | Higher investment wins under scarcity |
| E-D8 | D-07 | Do orphans matter? | orphan multiplier | Lower lineage persistence with high multiplier |
| E-T0 | T-10 | Calibration of the innovation rate | innovation rate and base success | Level 3 reached in most seeds, level 5 in few |
| E-T1 | T | Innovation rate | rate sweep | Faster early progress; saturating effect |
| E-T2 | T | Does population size drive technology? | population size sweep | Positive correlation with maximum level |
| E-T3 | T | Do isolated populations lose technology? | island versus connected, then reconnect | More loss events isolated; rebound after contact |
| E-T4 | T | Does teaching matter? | parental teaching on or off | Higher mean skill and level with teaching |
| E-T5 | T | Copy loss threshold | copy loss sweep | Complex techniques vanish above a fidelity threshold |
| E-T6 | T | Does cultivation change carrying capacity and settlement? | cultivation on or off | Higher density, smaller home ranges |
| E-T7 | T | Can farming cause collapse? | soil exhaustion on or off | Collapse and migration in some seeds |
| E-T8 | T | Does scarcity or surplus drive innovation? | food regime and thermal stress | Peak at moderate pressure; record |
| E-T9 | T | Independent invention and geography | connectivity | More independent inventions in poorly connected regions |
| E-K1 | K | Trade and specialization | trade on or off | Specialization requires trade |
| E-K2 | K | Inheritance and inequality | four inheritance rules | Inequality persists longer with eldest-child |
| E-K3 | K | Property and cultivation intensity | property on or off | More cultivation with property |
| E-K4 | K | Transport cost and price dispersion | transaction cost | Higher cost, more dispersion |
| E-K5 | K | Surplus and specialists | food surplus | Specialists appear after surplus |
| E-L1 | L | Scarcity and conflict | food level | More conflict under moderate scarcity |
| E-L2 | L | Technology and conflict | weapon effects on or off | Changes in conflict deadliness |
| E-L3 | L | Alliance size and outcomes | alliance weights | Larger alliances win more |
| E-L4 | L | Leadership and cohesion | leader follow weight | More cohesion with leaders |
| E-L5 | L | Institutions and drought resilience | norm enforcement on or off | Better survival with enforcement |
| E-M1 | M | Density and epidemic size | density sweep | Larger outbreaks at high density |
| E-M2 | M | Trade and spread | trade on or off | Faster spread with trade |
| E-M3 | M | Selection for resistance | repeated outbreaks | Resistance rises |
| E-M4 | M | Epidemics and technology loss | outbreak on or off | More loss events |
| E-N1 | N | Group size and lexicon convergence | group size sweep | Convergence slower in larger groups |
| E-N2 | N | Isolation and dialects | isolation on or off | Dialect divergence only when isolated |
| E-N3 | N | Deception and reputation | liar fraction | Reputation limits deception |

Every experiment follows X-11: prediction committed first, exploratory seeds while developing, confirmatory seeds once.

## Appendix K: Additional configuration

| Dataclass | Key fields (defaults) | Phase |
| --- | --- | --- |
| `WorldConfig` (extend) | `geography="default"`, `river_threshold` | C-09 |
| `OveruseConfig` | `enabled=False`, `overgraze_threshold=0.05`, `overgraze_death_probability=0.02`, `fertility_loss=0.02`, `fertility_recovery=0.0003` | C-11 |
| `ThermalConfig` | `enabled=False`, `comfort_low=0.35`, `comfort_high=0.75`, `thermal_cost=0.5` | C-12 |
| `SeasonConfig` (revised default) | `year_length_ticks=120` | C-13 |
| `LifeHistoryConfig` | `enabled=False`, `care_period=150`, `care_radius=3`, `care_energy_per_tick=0.4`, `care_loss=0.2`, `orphan_mortality_multiplier=3.0`, `juvenile_foraging_efficiency=0.5`, `follow_weight=0.6` | D-07 |
| `TechConfig` | `enabled=False`, `techniques=48`, `levels=6`, `landscape_seed=None`, `innovation_rate=0.0002`, `base_success=0.3`, `initial_skill=0.3`, `learn_rate=0.05`, `teach_boost=4`, `copy_loss=0.15`, `practice_gain=0.02`, `decay_rate=0.0005`, `max_active_techniques=12` | T |
| `EconomyConfig` | `enabled=False`, `trade_trust_threshold`, `transaction_cost`, `claim_upkeep`, `inheritance_rule` | K |
| `ConflictConfig` | `enabled=False`, `injury_cost`, `ally_radius=4`, `grievance_decay` | L |
| `DiseaseConfig` | `enabled=False`, `beta`, `duration`, `virulence`, `strain_tradeoff` | M |
| `SignalConfig` | `enabled=False`, `alphabet_size=8`, `signal_cost` | N |
| `InterventionConfig` | `enabled=True` for the web only, `allowed_parameters`, quotas | H-11 |

## Appendix L: Additional ADRs, risks and honest wording

**Planned ADRs.** 017 System pipeline and registry. 018 Invariants and crash dumps. 019 Time scale and generation length. 020 Prediction registry and seed sets. 021 Hydrology algorithm. 022 Technology landscape model. 023 Skill matrix and copy loss. 024 Intervention and command log. 025 Property and inheritance rules (v2.0). 026 Per-system performance budget.

| Risk | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- |
| Scope creep from the additions | High | High | Tiers, checkpoints CP1 to CP6, v1.0 and v2.0 split, Musts only in the fixed plan |
| Technology judged to be “scripted” | Medium | Medium | State clearly that the possibility space is generated from the seed while discovery, spread, loss and eras are emergent; show independent invention, differing discovery orders across seeds, and ablations |
| New systems slow the tick | Medium | High | 10 percent per-system budget, vectorization rule, benchmark gate |
| Calibration takes too long | High | Medium | Sensitivity analysis (X-08), regime search (X-09), calibration experiments before feature work |
| Too many parameters to explain | Medium | Medium | Trait roadmap, config tables, documented defaults, presets from the regime search |

**Honest wording for the README and interviews.**

- Technology: “Agents discover, spread, improve and lose techniques drawn from a seeded space of possible inventions; the order, timing, adoption and loss are produced by the simulation.”
- Culture and groups: “Groups are detected from the relationship graph and culture; they are not objects in the simulation.”
- Belief and ritual: use the three-level wording from G-06 (popular belief, shared habit, ritual-like practice).
- Never state that agents “developed religion”, “invented agriculture” or “formed civilizations” unless the detector and the ablation for that claim pass and the result is stored.

---

## Appendix M: Master task tracker and effort estimates

Tick items off as you finish them. Hours are **owner hours**: they include directing the AI, reviewing code, running and reading tests, and learning what you need to explain the result. Log actual hours in `docs/time-log.md` (date, task ID, hours). “Plan B” hours are the trimmed commitments of Appendix N; where they differ from the full estimate they are shown in brackets. Sprint tags show the Plan B schedule.

### Phase A: foundation (51 hours of Musts)

- [ ] A-13 Repository hygiene and AGENTS.md (Should, 3 h, S1)
- [ ] A-01 Baseline audit (Must, 3 h, S1)
- [ ] A-07 Continuous integration (Must, 4 h, S1)
- [ ] A-02 RNG stream registry and update order (Must, 6 h, S1)
- [ ] A-03 Golden determinism tests (Must, 4 h, S1)
- [ ] A-09 Remove placeholders (Must, 1 h, S1)
- [ ] A-10 Documentation skeleton (Must, 3 h, S1)
- [ ] A-04 Snapshots to disk (Must, 6 h, S2)
- [ ] A-05 Event log (Must, 4 h, S2)
- [ ] A-06 Metrics to disk and headless CLI (Must, 4 h, S2)
- [ ] A-11 System pipeline (Must, 8 h, S2)
- [ ] A-12a Invariant checker and crash dumps (Must, 4 h, S2)
- [ ] A-12b Config fuzzing and soak test (Must, 4 h, S3)
- [ ] A-08 Lint and type configuration (Should, 2 h, S3)
- [ ] A-14 Schema migrations (Should, 3 h, S4)
- [ ] **Gate A:** CI green on both systems, goldens and snapshots pass, CLI reproduces a run, README corrected, tag `phase-A-done`

### Phase B: scale and smoothness (57 hours of Musts; Plan B 54)

- [ ] B-01 Benchmark harness (Must, 5 h, S3)
- [ ] B-02 Profile and decide (Must, 3 h, S3)
- [ ] B-03 World field arrays (Must, 9 h, S3)
- [ ] B-04 Occupancy grid (Must, 5 h, S4)
- [ ] B-05 Fast perception (Must, 5 h, S4)
- [ ] B-06 Agent storage decision (Must, 2 h, S4; add about 14 h if struct of arrays is needed)
- [ ] B-07 Fast reproduction discovery (Must, 4 h, S4)
- [ ] B-08 Large worlds and population by count (Must, 6 h, S4)
- [ ] B-09 Separate simulation from viewer (Must, 9 h, S5)
- [ ] B-10 Rendering optimization (Must, 7 h \[4 h\], S5)
- [ ] B-12 Scaling curve (Must, 2 h, S5)
- [ ] B-11 Performance regression gate (Should, 2 h, S5)
- [ ] **Gate B:** scale targets met or justified, viewer smooth at 5,000 agents, tag `phase-B-done`

### Track X: experiments (27 hours of Musts)

- [ ] X-01 Results on disk (inside A-06)
- [ ] X-02 Parallel runner (Must, 5 h, S5)
- [ ] X-05 Ablation suite (Must, 5 h, S6)
- [ ] X-03 Sweeps and replicates (Must, 5 h, S7)
- [ ] X-11 Statistical hygiene (Must, 4 h, S7)
- [ ] X-04 Plots and reports (Must, 4 h, S8)
- [ ] X-07 Provenance and verify command (Must, 2 h, S8)
- [ ] X-06 Experiment catalog (Must, 2 h, S9, then continuous)
- [ ] X-08 Sensitivity analysis (Should, 4 h)
- [ ] X-10 Open-endedness metrics (Should, 5 h)
- [ ] X-09 Regime search (Should, 6 h)
- [ ] X-12 Results index site (Should, 3 h)
- [ ] X-13 Reproducibility container (Should, 3 h)

### Phase C: ecology (30 hours of Musts)

- [ ] C-13 Time-scale calibration (Must, 3 h, S6)
- [ ] C-01 Flora lifecycle and death (Must, 5 h, S6)
- [ ] C-02 Seasons (Must, 6 h, S6)
- [ ] C-04 Terrain movement cost (Must, 4 h, S6)
- [ ] C-05 Spatial memory (Must, 7 h, S7)
- [ ] C-08 Ecology experiments and calibration (Must, 5 h, S7)
- [ ] C-03 Climate events (Should, 5 h)
- [ ] C-06 Food quality variety (Should, 3 h)
- [ ] C-09 Rivers, lakes and island modes (Should, 7 h)
- [ ] C-14 Pathfinding around barriers (Should, 6 h; pair with C-09)
- [ ] C-11 Overuse feedback (Should, 4 h)
- [ ] C-12 Thermal stress (Should, 3 h)
- [ ] C-07 Thirst and water (Stretch, 6 h)
- [ ] C-10 Material layers (Stretch, 6 h)
- [ ] **Gate C:** boom and bust in at least 80 percent of 20 seeds, memory test passes, tag `phase-C-done`

### Phase D: evolution (21 hours of Musts; Plan B 18)

- [ ] D-01 Trait registry (Must, 6 h, S8)
- [ ] D-02 Costs for every trait (Must, 3 h, S8)
- [ ] D-04 Lineage analytics (Must, 6 h, S8)
- [ ] D-05 Selection experiments (Must, 6 h \[3 h: E-D1, E-D2, E-D4\], S8)
- [ ] D-03 New traits (Should, 4 h)
- [ ] D-07 Life stages and parental care (Should, 7 h)
- [ ] D-09 Speciation detection (Should, 4 h)
- [ ] D-06 Neural brains (Stretch, 12 h)
- [ ] **Gate D:** three selection experiments confirm predictions, neutral control drifts only, tag `phase-D-done`

### Phase E: social (28 hours of Musts; Plan B 26)

- [ ] E-01 Neighbour queries (Must, 3 h, S9)
- [ ] E-02 Relationship store (Must, 5 h, S9)
- [ ] E-03 Kin recognition (Must, 2 h, S9)
- [ ] E-04 Interaction and sharing (Must, 6 h, S9)
- [ ] E-05 Cheaters and exploitation (Must, 4 h, S9)
- [ ] E-07 Social metrics (Must, 3 h, S9)
- [ ] E-08 Social experiments (Must, 5 h \[3 h: kin selection, reciprocity ablation, cheater invasion\], S10)
- [ ] E-06 Reputation and gossip (Should, 5 h)
- [ ] E-09 Inspector additions (Should, 3 h)
- [ ] **Gate E:** relationship store bounded and fast, sharing costly and exploitable, kin selection visible, tag `phase-E-done`

### Phase F: culture and groups (37 hours of Musts; Plan B 35)

- [ ] F-01 Cultural vector and tag (Must, 4 h, S10)
- [ ] F-02 Social learning (Must, 5 h, S10)
- [ ] F-03 Culture affects behaviour (Must, 4 h, S10)
- [ ] F-04 Tag-based preference (Must, 2 h, S10)
- [ ] F-05 Group detection (Must, 7 h, S10)
- [ ] F-06 Group metrics (Must, 3 h, S11)
- [ ] F-07 Cultural metrics (Must, 2 h, S11)
- [ ] F-08 Axelrod replication (Must, 5 h, S11)
- [ ] F-09 Culture experiments (Must, 5 h \[3 h: E-F1, E-F3, E-F7\], S11)
- [ ] **Gate F:** Axelrod replication passes, groups persist, no group or religion fields in the engine, tag `phase-F-done`

### Phase G or T-lite (not in Plan B; choose at CP4 only if ahead)

- [ ] Phase G Musts: G-01 3 h, G-02 6 h, G-03 3 h, G-04 3 h, G-06 5 h, G-07 4 h (24 h total); G-05 Should 5 h
- [ ] T-lite: T-01 4 h, T-02 6 h, T-03 4 h, T-04 5 h, T-05 6 h, T-06 3 h, T-08 4 h, E-T0 and E-T2 4 h (36 h total); D-07 and C-12 become Musts

### Phase H: web platform (104 hours of Musts; Plan B 84)

- [ ] H-01 Interface layer (Must, 6 h, S11)
- [ ] H-02 Wire protocol (Must, 6 h, S11)
- [ ] H-03 FastAPI application (Must, 12 h, S12)
- [ ] H-04 Worker and job model (Must, 12 h \[6 h: stage 1 only\], S12)
- [ ] H-05 Persistence (Must, 10 h \[6 h: SQLite\], S12)
- [ ] H-06 Quotas, limits and safety (Must, 5 h, S13)
- [ ] H-07 Frontend (Must, 30 h \[20 h: Observatory, Agent Explorer, Controls, one analytics page\], S13)
- [ ] H-08 Replay and demo mode (Must, 8 h, S14)
- [ ] H-09 Containers and deployment (Must, 12 h, S14)
- [ ] H-14 Public security hardening (Must before public, 3 h, S14)
- [ ] H-10 Web observability (Should, 3 h)
- [ ] H-11 Interventions and scenarios (Should, 5 h)
- [ ] H-13 Viewer power features (Should, 6 h)
- [ ] H-12 Forking worlds (Stretch, v2.0)
- [ ] **Gate H:** a stranger can create and watch a 1,000 agent world, reconnect works, demo mode works with the API off, tag `phase-H-done`

### Phase I: polish and release (37 hours of Musts; Plan B 34)

- [ ] I-05 Architecture documentation (Must, 4 h, S7, then keep current)
- [ ] I-02 Ablation report (Must, 3 h, S14)
- [ ] I-01 Results book (Must, 8 h \[5 h: five pages\], buffer)
- [ ] I-03 Benchmarks table (Must, 3 h, buffer)
- [ ] I-04 README rewrite (Must, 4 h, buffer)
- [ ] I-06 Quality sweep (Must, 4 h, buffer)
- [ ] I-07 Demo script and interview preparation (Must, 5 h, buffer)
- [ ] I-08 Bug bash and rehearsal (Must, 6 h, buffer)
- [ ] I-09 Chronicle and biographies (Should, 8 h)
- [ ] I-10 Notebooks and extension guide (Should, 6 h)
- [ ] I-11 Media kit (Should, 3 h)
- [ ] I-12 Scaling-out design note (Should, 3 h)
- [ ] I-13 ODD description and config reference (Should, 4 h)
- [ ] I-14 Portfolio write-up and video (Should, 4 h)
- [ ] **Release gate:** truthful README, live demo, benchmarks and results committed, tag `v1.0.0`

### v2.0 rough estimates (for planning only)

Phase T about 53 h, Phase K about 30 h, Phase L about 40 h, Phase N about 20 h, Phase M about 18 h, Phase O about 35 h, plus C-10, H-12 and T-11 about 25 h. Re-estimate each phase when it is about to start.

## Appendix N: Capacity check, Plan B and cut list

The full plan (**Plan A**: sections 4 to 15 with the Musts of section 16) asks for more hours than the stated 10 to 15 hours per week can supply. Plan B is the recommended commitment. **Where Plan B’s sprint assignments differ from the calendar in section 4, Plan B wins.**

### N.1 Hours available against hours needed

| Scenario | Hours from 21 Dec to 18 Jul (30 weeks) |
| --- | --- |
| 10 hours per week | 300 |
| 12.5 hours per week | 375 |
| 15 hours per week | 450 |
| 12 hours per week until 23 May, then 20 per week in the summer break | 424 |

| Plan | Hours of Musts | With contingency |
| --- | --- | --- |
| Plan A (everything in sections 4 to 15 plus the Musts of 16 and 23) | 416 | 478 with 15 percent |
| Plan B (trimmed with the cut list below) | 359 | 395 with 10 percent |

Reading: Plan A needs about 15 hours per week with no contingency. Plan B fits 12.5 hours per week with a small margin, and has real room if the summer break gives 20 hours per week.

### N.2 Cut list (applied in this order to reach Plan B)

| Cut | Hours saved |
| --- | --- |
| Phase G and T-lite deferred to v2.0 (decision at CP4 may bring one back) | 24 |
| H-07 frontend limited to Observatory, Agent Explorer, Controls and one analytics page | 10 |
| D-05, E-08 and F-09 reduced to the three most informative experiments each | 7 |
| H-04 stage 2 (Redis leases, separate worker service) deferred; v1.0 hosts sessions as processes on one always-on service | 6 |
| H-05 uses SQLite on the server; PostgreSQL and Alembic move to v1.1 | 4 |
| I-01 results book limited to five pages | 3 |
| B-10 limited to culling and level of detail | 3 |
| **Total** | **57** |

The deferred items stay in the guide with full task cards, so they can be picked up without redesign. Neither deferral weakens the engine or the interview story. If you want the Postgres and worker-lease story in interviews, restore H-04 stage 2 and H-05 first when hours allow.

### N.2b Plan B sprint plan

| Sprint | Tasks | Hours | Load of 25 |
| --- | --- | --- | --- |
| S1 | A-13, A-01, A-07, A-02, A-03, A-09, A-10 | 24 | 96 percent |
| S2 | A-04, A-05, A-06, A-11, A-12a | 26 | 104 percent |
| S3 | B-01, B-02, B-03, A-12b, A-08 | 23 | 92 percent |
| S4 | B-04, B-05, B-06, B-07, B-08, A-14 | 25 | 100 percent |
| S5 | B-09, B-10, B-12, B-11, X-02 | 22 | 88 percent |
| S6 | C-13, C-01, C-02, C-04, X-05 | 23 | 92 percent |
| S7 | C-05, C-08, X-03, X-11, I-05 | 25 | 100 percent |
| S8 | D-01, D-02, D-04, D-05, X-04, X-07 | 24 | 96 percent |
| S9 | E-01, E-02, E-03, E-04, E-05, E-07, X-06 | 25 | 100 percent |
| S10 | E-08, F-01, F-02, F-03, F-04, F-05 | 25 | 100 percent |
| S11 | F-06, F-07, F-08, F-09, H-01, H-02 | 25 | 100 percent |
| S12 | H-03, H-04 (stage 1), H-05 (SQLite) | 24 | 96 percent |
| S13 | H-06, H-07 (reduced) | 25 | 100 percent |
| S14 | H-08, H-09, H-14, I-02 | 26 | 104 percent |
| Buffer (S15) | I-01, I-03, I-04, I-06, I-07, I-08 | 27 | 108 percent |
| **Total** |  | **369** | 98 percent of 375 |

The plan has almost no slack, which is why the checkpoints matter. Shoulds that are not in this table (C-03, C-06, C-09, C-11, C-12, C-14, D-03, D-07, D-09, E-06, E-09, X-08 to X-13, H-10, H-11, H-13, I-09 to I-14) are paid for only by slack, summer hours or hours saved by finishing a sprint early.

### N.3 Rules for keeping the plan honest

1. **Log time from day one.** At CP1 compute the **velocity factor**: actual hours divided by estimated hours for finished tasks. Multiply the remaining estimates by it. A factor above 1.2 means apply the cut list immediately and consider restoring nothing.
2. **80 percent rule.** At each checkpoint the remaining Musts must not exceed 80 percent of the remaining capacity. If they do, cut the next item on the list.
3. **Never cut:** tests, determinism, the benchmark gate, the demo mode fallback, honest documentation.
4. **Spending slack.** If you are ahead, spend it in this order: C-09 with C-14 (geography), C-12, D-07, X-08, H-11, I-09, I-11, I-14, E-06, D-09. The first four unlock the technology phase later.
5. **CP4 decision.** Choose Phase G or T-lite for Sprint 11 only if the velocity factor is at most 1.0 and Sprint 10 finished on time. Otherwise choose neither and start v2.0 with it.
6. **Summer break.** If the break gives 20 or more hours per week from late May, use the extra hours first for H-04 stage 2, H-05 PostgreSQL, the full H-07, then T-lite.

---

## Appendix O: Learning plan and references

You said you will learn along the way, and the project is meant to be discussed in interviews, so understanding matters as much as working code. **The explain-back rule:** before merging each phase, explain every task in it aloud for two minutes without looking at the code. If you cannot, ask the AI to teach you with a small worked example, then try again. A task you cannot explain is not finished.

| Phase | Understand first | Explain-back test |
| --- | --- | --- |
| A | Seeds and repeatable randomness; what a hash digest is; editable installs, `python -m` and why file-path runs break imports; what a golden test protects | Why two runs with the same seed must produce the same digest, and what would break it |
| B | Python object overhead versus NumPy arrays; profiling; occupancy grids; processes and shared memory; frame time versus tick time | Why the viewer stays smooth when the simulation is slow, and where each tick’s time goes |
| C | Logistic growth and carrying capacity; seasons as sine waves; feature flags and ablation; why parameters need calibration | What happens to the population when you halve food, and how you would know it is the cause |
| D | Heritability, selection versus drift, trade-offs; confidence intervals, effect size and p-values; why a neutral control is needed | How you would show that vision evolved because of selection and not by chance |
| E | Hamilton’s rule; reciprocity and cheaters; simple graph measures (degree, clustering) | Why sharing with kin can evolve and sharing with strangers needs more |
| F | The Axelrod culture model; cultural versus genetic inheritance; community detection and modularity; why groups are detected, not stored | How a group can exist in the results without being a field anywhere in the engine |
| G and T | Reinforcement of coincidental links (superstition); costly signalling; cumulative culture; the adjacent possible | Why small isolated populations lose complex techniques |
| H | REST versus WebSocket; binary frames and deltas; idempotent commands; leases; relational schemas; React and Pixi division of work | What happens when a client disconnects and reconnects mid-run |
| I | Telling a technical story: problem, approach, numbers, limits | A 2-minute walkthrough that an interviewer can follow |

### Reading and sources

Check bibliographic details before quoting any of these in public.

**Modelling and emergence**

- Railsback and Grimm, *Agent-Based and Individual-Based Modeling: A Practical Introduction* (2nd edition, 2019).
- Epstein and Axtell, *Growing Artificial Societies* (1996): the Sugarscape model.
- Downey, *Think Complexity* (2nd edition): cellular automata, networks and agent-based models in Python.
- Grimm and colleagues, the ODD protocol papers (2006 and its updates in 2010 and 2020), for I-13.
- Schelling, “Dynamic models of segregation” (1971).

**Evolution, culture, cooperation and technology**

- Axelrod, “The dissemination of culture” (1997).
- Boyd and Richerson, *Culture and the Evolutionary Process* (1985).
- Henrich, “Demography and cultural evolution” (2004, the Tasmanian case) and *The Secret of Our Success* (2016).
- Powell, Shennan and Thomas, “Late Pleistocene demography and the appearance of modern human behavior” (2009).
- Hamilton, “The genetical evolution of social behaviour” (1964).
- Nowak and Sigmund, “Evolution of indirect reciprocity by image scoring” (1998).
- Riolo, Cohen and Axelrod, “Evolution of cooperation without reciprocity” (2001): tag-based cooperation.
- Norenzayan and colleagues, “The cultural evolution of prosocial religions” (2016).
- Kauffman, *The Origins of Order* (1993): rugged landscapes and the adjacent possible.
- Bedau and Packard, “Measurement of evolutionary activity, teleology, and life” (1992), for X-10.
- Rosenzweig, “Paradox of enrichment” (1971), for O-07.

**Software engineering**

- Percival and Gregory, *Architecture Patterns with Python*.
- Kleppmann, *Designing Data-Intensive Applications*: logs, replication, idempotency, consistency (for H).
- Gorelick and Ozsvald, *High Performance Python*.
- Okken, *Python Testing with pytest*; the Hypothesis documentation for property-based tests.
- Official documentation: NumPy, FastAPI, Pydantic, SQLAlchemy, PixiJS, Next.js, MDN for WebSocket.

## Appendix P: Environment setup and troubleshooting

### Setup (Windows PowerShell shown; Linux and macOS use `source .venv/bin/activate`)

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev,analysis,viewer]"
python -m pytest -q
python -m eidolon.main
```

With `uv`: `uv sync --all-extras`, then `uv run pytest` and `uv run python -m eidolon.main`. Always run the viewer and tools with `python -m ...` from the repository root, not by file path.

### Common problems

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| `ModuleNotFoundError: eidolon` | Package not installed in the active environment, or running a file by path | Activate the right environment, run `pip install -e .`, use `python -m eidolon.main` |
| `ModuleNotFoundError: src` | Imports written as `from src.eidolon...` | Always write `from eidolon...`; remove the `src` prefix everywhere |
| PowerShell refuses to activate the environment | Script execution policy | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then activate again |
| pytest finds no tests or imports the wrong copy | `testpaths` or package install problem | Check `[tool.pytest.ini_options]` in `pyproject.toml`; reinstall in editable mode |
| Pygame window fails on a server or CI | No display | Set `SDL_VIDEODRIVER=dummy` and `SDL_AUDIODRIVER=dummy` |
| `noise` fails to build on Linux or a new Python | No compiler or wheel | Install build tools, or follow the replacement decision recorded in the ADR from A-07 |
| Same seed gives different results | Hidden nondeterminism (set order, global random, float reductions, time) | Compare digests tick by tick with `state_digest`, bisect to the first difference, read P-1 |
| Parallel experiments crash on Windows | Missing `if __name__ == "__main__":` guard or an unpicklable object | Add the guard; pass only plain data in run specifications |
| Memory grows during long runs | Unbounded lists, caches or event buffers | Use `tracemalloc`; check ring buffers and relationship stores; run the soak test |
| Tests are slow | Large worlds in unit tests | Use 16 by 16 or 32 by 32 fixtures; `--durations=15` shows the worst offenders |
| Golden digests differ only on one operating system | Float reduction, BLAS, or line-ending differences in fixtures | Check P-1; confirm `.gitattributes` keeps LF in golden files |
| Frontend cannot connect to the API | CORS, wrong URL or token | Check the origin allow-list and the per-simulation token (P-7) |

## Appendix Q: `AGENTS.md` template

Create this file at the repository root in task A-13. Copy the same content to `CLAUDE.md`. Edit the commands to match the repository once they exist.

```
# AGENTS.md: instructions for AI coding agents working on Eidolon

## Project
Eidolon is a deterministic, seeded multi-agent civilization simulator in Python
(src/eidolon). The engine must never import pygame, fastapi, redis or sqlalchemy.
Viewers and the web layer read snapshots only.

## Commands
- Install: pip install -e ".[dev,analysis,viewer]"
- Fast tests: python -m pytest -q
- Full tests: python -m pytest -q -m "slow or stat"
- Lint: ruff check src tests
- Headless run: python -m eidolon.run --seed 1 --ticks 1000 --out results/dev
- Viewer: python -m eidolon.main
- Benchmarks: python benchmarks/bench_sim.py
- Regenerate goldens (only with an approved ADR): python scripts/regen_goldens.py --confirm

## Before you change anything
1. Run git status, git log -5 --oneline and the fast tests; note the passing count.
2. Read the task card you were given and the files it names.
3. Work on exactly one task ID. Do not start another.

## Rules
1. Never invent code that exists. If a named file or function is missing, stop and report.
2. Keep behaviour unchanged unless the task says otherwise. New mechanisms sit behind a
   config flag (enabled = False by default) and draw no random numbers when off.
3. Determinism: no global random, no time, no iteration over sets or objects by identity.
   Use the named RNG streams and helpers in core/rng.py (random() and getrandbits() only).
4. Simulation-affecting floats: no np.sum, np.mean, matmul or einsum on floats (policy P-1).
5. Config: new parameters go in config.py with defaults, types, docstrings and validation,
   plus tests.
6. Tests ship with the code. Add the tests listed in the task. Never reduce the passing count.
7. Measure before optimizing: quote before and after numbers from the benchmark harness.
8. Document: update CHANGELOG.md and relevant docs; write an ADR for architectural choices.
9. No new dependency without an ADR.
10. Do not claim features in the README or docs that are not implemented and verified.
11. Stop and ask when: the task is ambiguous, existing results would change without an
    approved ADR, a benchmark regresses by more than 10 percent, or a new dependency is needed.

## Code style
Python 3.11+, type hints on public functions, a module docstring stating purpose and
invariants, names that carry units (_ticks, _probability, _fraction), typed exceptions from
eidolon.errors, logging instead of print.

## Finishing a task
Run the fast tests and lint, then reply with:
Task: <ID> <title>
Changed files: <list>
Tests: <before> -> <after>, all passing: yes/no
Benchmarks: <before> -> <after> (if relevant)
Config added: <names and defaults>
Determinism: goldens unchanged / regenerated (reason)
Docs updated: <list>
Open questions or risks: <list>
```

End of guide.
