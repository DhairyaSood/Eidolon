"""Simulation-shaped snapshot views for the viewer.

A :class:`SnapshotView` bundles all the data the renderer and inspector need,
extracted from a live :class:`~eidolon.core.simulation.Simulation`. The viewer
consumes snapshots, never live engine objects, so the simulation can run in a
separate process without the viewer ever blocking on a tick.

SnapshotView is **simulation-shaped**: it provides the same attributes that the
existing renderer and inspector code reads from a live
:class:`~eidolon.core.simulation.Simulation`. This means NO existing renderer or
inspector code needs to be modified — they read the same attribute names from a
snapshot as from a live simulation.

SnapshotAgent and SnapshotTile are dedicated snapshot types (not the live
Agent/Tile classes) so they can safely hold copied data without affecting the
live simulation.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from eidolon.agents.identity import AgentIdentity
from eidolon.agents.phenotype import Phenotype
from eidolon.world.flora import FloraType
from eidolon.world.position import Position


@dataclass(frozen=True)
class SnapshotTile:
    """Frozen copy of a Tile's static and dynamic fields for a snapshot."""

    biome: object
    elevation: float
    temperature: float
    moisture: float
    food: float
    food_capacity: float
    growth_rate: float
    flora: Optional[FloraType]


@dataclass(frozen=True)
class SnapshotAgent:
    """Frozen copy of an agent's state for a snapshot."""

    id: int
    position: Position
    alive: bool
    energy: float
    hunger: float
    age: int | None
    phenotype: Phenotype
    identity: AgentIdentity
    recent_positions: tuple[Position, ...]
    last_reproduction_tick: int | None
    reproductive_drive: float


@dataclass(frozen=True)
class _SnapshotWorld:
    """Thin world wrapper used by SnapshotView."""

    tiles: list[list[SnapshotTile]]
    width: int
    height: int

    def get_tile(self, position: Position) -> SnapshotTile:
        return self.tiles[position.y][position.x]


@dataclass(frozen=True)
class _SnapshotPopulationLifecycle:
    """Thin population lifecycle wrapper."""
    births: int


@dataclass(frozen=True)
class SnapshotView:
    """Read-only snapshot of simulation state at a single tick."""

    world: _SnapshotWorld
    agents: list[SnapshotAgent]
    clock: object
    population_lifecycle: _SnapshotPopulationLifecycle
    config: object
    seed: int


@dataclass(frozen=True)
class _SnapshotClock:
    """Thin clock wrapper read by renderer."""
    tick: int


@dataclass(frozen=True)
class _SnapshotConfig:
    """Thin config wrapper read by renderer."""
    needs: object
    reproduction: object


def build_snapshot_view(simulation) -> SnapshotView:
    """Build a SnapshotView from a live simulation."""

    # --- Snapshot tiles ---
    tiles: list[list[SnapshotTile]] = []
    for y in range(simulation.world.height):
        row: list[SnapshotTile] = []
        for x in range(simulation.world.width):
            tile = simulation.world.tiles[y][x]
            row.append(
                SnapshotTile(
                    biome=tile.biome,
                    elevation=tile.elevation,
                    temperature=tile.temperature,
                    moisture=tile.moisture,
                    food=tile.food,
                    food_capacity=tile.food_capacity,
                    growth_rate=tile.food_growth_rate,
                    flora=tile.flora,
                )
            )
        tiles.append(row)

    # --- Snapshot agents ---
    agents: list[SnapshotAgent] = []
    for agent in simulation.agents:
        identity = agent.identity
        agents.append(
            SnapshotAgent(
                id=agent.id,
                position=agent.position,
                alive=agent.alive,
                energy=agent.energy,
                hunger=agent.hunger,
                age=agent.age,
                phenotype=agent.phenotype,
                identity=AgentIdentity(
                    agent_id=identity.agent_id,
                    birth_tick=identity.birth_tick,
                    generation=identity.generation,
                    parent_ids=tuple(identity.parent_ids),
                ),
                recent_positions=tuple(
                    Position(p.x, p.y) for p in agent.recent_positions
                ),
                last_reproduction_tick=agent.last_reproduction_tick,
                reproductive_drive=agent.reproductive_drive,
            )
        )

    # --- Thin world wrapper ---
    world = _SnapshotWorld(
        tiles=tiles,
        width=simulation.world.width,
        height=simulation.world.height,
    )

    # --- Thin population lifecycle wrapper ---
    pop = _SnapshotPopulationLifecycle(births=simulation.population_lifecycle.births)

    # --- Clock wrapper ---
    clock = _SnapshotClock(tick=simulation.clock.tick)

    # --- Config wrapper ---
    config = _SnapshotConfig(
        needs=simulation.config.needs,
        reproduction=simulation.config.reproduction,
    )

    return SnapshotView(
        world=world,
        agents=agents,
        clock=clock,
        population_lifecycle=pop,
        config=config,
        seed=simulation.config.run.seed,
    )
