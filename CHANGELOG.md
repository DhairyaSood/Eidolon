# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Baseline audit documentation (`docs/baseline.md`)
- Known limitations documentation (`docs/known-limitations.md`)
- Progress tracking (`code_docs/progress.md`)

### Changed
- Updated README with flora spreading feature (pre-existing change)

---

## [0.1.0] - 2026-12-19

### Added
- Initial project structure
- Deterministic procedural world generation (Perlin noise elevation, temperature, moisture, biome classification)
- Environment-aware flora and decoration placement
- Food growth, consumption, and flora spreading
- Autonomous agents with needs (hunger, energy, age)
- Vision-based perception and utility-based food targeting
- Wander and mate-seek movement
- Hard occupancy blocking (one agent per tile)
- Sexual reproduction with lineage identity
- Midpoint inheritance with bounded mutation
- Reproductive drive mechanics
- Stochastic mortality (infant, random, old-age, starvation)
- Experiment framework with checkpoints, metrics, comparison, statistical analysis
- Pygame "Field Observatory" renderer with camera, layers, ASCII mode, inspector, timeline seek

### Known Issues
- RNG streams use seed offsets (K-02)
- Empty placeholder files: `ai/utility.py`, `world/layers.py` (K-03)
- No save/load to disk (K-04)
- One agent per tile limits population (K-05)
- Tile objects and Python loops limit scaling (K-06)
- No continuous integration (K-08)
- Windows-only verified (K-09)
- Agent update order undocumented (K-10)