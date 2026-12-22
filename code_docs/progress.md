# Eidolon Progress Log

This file tracks progress through the **Eidolon Master Build Guide**, recording completed tasks, changes made, tests run, and active statuses.

## Current Project Status
- **Baseline:** Python 3.11.9, pytest 9.1.1, 191 passing tests.
- **Current Phase:** Phase A: Foundation hardening (Sprint 1)

---

## Task Log

### Phase A: Foundation Hardening

#### A-01: Baseline audit (Must)
- **Status:** Completed
- **Evidence:** `CHANGELOG.md` updated, baseline test count verified (176).

#### A-02: RNG stream registry and update-order fairness (Must)
- **Status:** Completed
- **Evidence:** `src/eidolon/core/rng.py`, `src/eidolon/core/simulation.py` implemented. Commit: 698f7be.

#### A-03: Golden determinism tests and state digest (Must)
- **Status:** Completed
- **Evidence:** `src/eidolon/core/digest.py` updated to include `next_agent_id` and `population_lifecycle` state. `tests/golden/expected_digests.json` regenerated with new digest format. Commit: 698f7be.

#### A-04: Snapshots to disk (Must)
- **Status:** Completed
- **Evidence:** Created `src/eidolon/persistence/snapshot.py` with `save_snapshot()` and `load_snapshot()` functions. Created `tests/persistence/test_snapshot.py` with 6 passing tests.

#### A-05: Event log (Must)
- **Status:** Completed
- **Evidence:** Created `src/eidolon/core/events.py` with Event, EventKind enum, EventLog class. Modified `src/eidolon/core/simulation.py` to log BIRTH and DEATH events. Created `tests/simulation/test_events.py` with 5 passing tests.

#### A-06: Metrics to disk and headless CLI (Must)
- **Status:** Completed
- **Evidence:** Fixed `src/eidolon/run.py` to write metrics, events, and snapshots. Added `deaths` counter to `PopulationLifecycle`. Fixed checkpoint restoration test and reproduction test bounds. Added CLI tests: `test_cli_writes_output_files` and `test_cli_same_invocation_gives_identical_metrics`. Tests: 191 passed in 258.56s. Commit: fde4824.

#### A-07: Continuous integration (Must)
- **Status:** Completed
- **Evidence:** `.github/workflows/ci.yml` implemented.

#### A-08: Linting and Type Checking
- **Status:** Completed
- **Evidence:** Configured ruff with rules E, F, I, B, UP in `pyproject.toml`. Fixed linting issues in source and test files. Tests: 191 passed. Commit: 133e18d.

#### A-09: Cleanup empty placeholders
- **Status:** Completed
- **Evidence:** Deleted `src/eidolon/ai/utility.py` and `src/eidolon/world/layers.py`. Confirmed zero code references remain.

#### A-10: Docs skeleton
- **Status:** Completed
- **Evidence:** Created `docs/architecture.md` with layered diagram. Copied `docs/known-limitations.md` from `code_docs/`. Commit: 133e18d.

#### A-11: System registry and tick order
- **Status:** Not started
- **Evidence:** None.

#### A-12: Invariants and fuzz tests
- **Status:** Not started
- **Evidence:** None.

### Phase B: Performance and Scale

#### B-01: Benchmark harness
- **Status:** Not started

#### B-02: Performance profiling
- **Status:** Not started

#### B-03: World fields (NumPy)
- **Status:** Not started
