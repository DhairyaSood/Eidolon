"""Snapshot persistence: save and load complete simulation state to disk.

Format: gzip-compressed JSON with schema versioning.
No pickle is used for security and cross-version compatibility.
"""

from __future__ import annotations

import gzip
import json
import random
from collections import deque
from dataclasses import dataclass, fields, is_dataclass
from enum import Enum
from pathlib import Path
from typing import Any, get_args, get_origin, get_type_hints

from eidolon.agents.agent import Agent
from eidolon.agents.identity import AgentIdentity
from eidolon.agents.phenotype import Phenotype
from eidolon.agents.sex import Sex
from eidolon.config import EidolonConfig, config_to_dict
from eidolon.core.clock import SimulationClock
from eidolon.core.rng import RngStreams, RngStreamName
from eidolon.core.simulation import Simulation
from eidolon.core.population_lifecycle import PopulationLifecycle
from eidolon.world.biome import Biome
from eidolon.world.decoration import DecorationType
from eidolon.world.flora import FloraType
from eidolon.world.position import Position
from eidolon.world.tile import Tile
from eidolon.world.world import World


SNAPSHOT_SCHEMA_VERSION = 1


def _serialize_rng_state(state: Any) -> Any:
    """Convert random.Random.getstate() tuple to JSON-serializable format."""
    if state is None:
        return None
    version, internal_state, gauss_next = state
    return {
        "version": version,
        "internal_state": list(internal_state),
        "gauss_next": gauss_next,
    }


def _deserialize_rng_state(data: Any) -> Any:
    """Convert JSON-serializable format back to random.Random state tuple."""
    if data is None:
        return None
    return (
        data["version"],
        tuple(data["internal_state"]),
        data["gauss_next"],
    )


def _convert_config_value(value: Any, field_type: type | str) -> Any:
    """Convert a JSON-deserialized value to match the expected field type."""
    # Resolve string annotations (from __future__ import annotations)
    if isinstance(field_type, str):
        # We need to resolve the string annotation
        # field_type is a string like 'PopulationConfig', we need to look it up in the module
        # For simplicity, we'll use a different approach: handle string annotations in _dict_to_dataclass
        # by using get_type_hints
        return value

    if field_type is None:
        return value

    origin = get_origin(field_type)
    args = get_args(field_type)

    # Handle dict[KeyType, ValueType] with enum keys (e.g. dict[Biome, float])
    if origin is dict and args and len(args) == 2:
        key_type, _val_type = args
        if isinstance(value, dict):
            if isinstance(key_type, type) and issubclass(key_type, Enum):
                return {key_type[str(k)]: v for k, v in value.items()}
            return dict(value)
        return value

    # Handle Enum types
    if isinstance(field_type, type) and issubclass(field_type, Enum):
        return field_type[str(value)]

    # Handle nested dataclasses
    if is_dataclass(field_type):
        if isinstance(value, dict):
            return _dict_to_dataclass(value, field_type)
        return value

    return value


def save_snapshot(simulation: Simulation, path: str | Path) -> None:
    """Save a complete simulation state to a gzip-compressed JSON file.

    Args:
        simulation: The simulation to save.
        path: File path for the snapshot.

    Raises:
        TypeError: If simulation is not a Simulation instance.
        OSError: If the file cannot be written.
    """
    if not isinstance(simulation, Simulation):
        raise TypeError("simulation must be a Simulation instance.")

    # Serialize world tiles row by row
    world_tiles: list[list[dict[str, Any]]] = []
    for row in simulation.world.tiles:
        tile_row: list[dict[str, Any]] = []
        for tile in row:
            tile_row.append({
                "biome": tile.biome.name if tile.biome is not None else None,
                "elevation": tile.elevation,
                "temperature": tile.temperature,
                "moisture": tile.moisture,
                "flora": tile.flora.name if tile.flora is not None else None,
                "decoration": tile.decoration.name if tile.decoration is not None else None,
                "food": tile.food,
                "food_capacity": tile.food_capacity,
                "food_growth_rate": tile.food_growth_rate,
            })
        world_tiles.append(tile_row)

    # Serialize agents
    agent_snapshots: list[dict[str, Any]] = []
    for agent in simulation.agents:
        agent_snapshots.append({
            "agent_id": agent.id,
            "position_x": agent.position.x,
            "position_y": agent.position.y,
            "energy": float(agent.energy) if agent.energy is not None else 0.0,
            "hunger": float(agent.hunger) if agent.hunger is not None else 0.0,
            "age": int(agent.age) if agent.age is not None else 0,
            "phenotype": {
                "vision_radius": agent.phenotype.vision_radius,
                "metabolic_rate": agent.phenotype.metabolic_rate,
                "feeding_efficiency": agent.phenotype.feeding_efficiency,
                "sex": agent.phenotype.sex.name,
            },
            "identity": {
                "agent_id": agent.identity.agent_id,
                "birth_tick": agent.identity.birth_tick,
                "parent_ids": list(agent.identity.parent_ids),
                "generation": agent.identity.generation,
            },
            "recent_positions": [
                [p.x, p.y] for p in agent.recent_positions
            ],
            "alive": bool(agent.alive),
            "last_reproduction_tick": agent.last_reproduction_tick,
            "reproductive_drive": float(agent.reproductive_drive),
        })

    # Serialize RNG stream states (convert random state tuples to JSON-friendly format)
    rng_states_raw = simulation.rng_streams.get_all_states()
    rng_states: dict[str, Any] = {}
    for name in RngStreamName.all_streams():
        rng_states[name] = _serialize_rng_state(rng_states_raw.get(name))

    # Serialize population lifecycle counters
    lifecycle = simulation.population_lifecycle

    snapshot_data: dict[str, Any] = {
        "schema_version": SNAPSHOT_SCHEMA_VERSION,
        "config": config_to_dict(simulation.config),
        "tick": simulation.clock.tick,
        "world": {
            "width": simulation.world.width,
            "height": simulation.world.height,
            "tiles": world_tiles,
        },
        "agents": agent_snapshots,
        "rng_states": rng_states,
        "next_agent_id": simulation.next_agent_id,
        "population_lifecycle": {
            "initial_population": lifecycle.initial_population,
            "births": lifecycle.births,
            "deaths": lifecycle.deaths,
            "reproduction_attempts": lifecycle.reproduction_attempts,
            "successful_matings": lifecycle.successful_matings,
            "mutation_events": lifecycle.mutation_events,
        },
    }

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with gzip.open(path, "wt", encoding="utf-8") as f:
        json.dump(snapshot_data, f, indent=2)


def _dict_to_dataclass(data: dict, cls: type) -> Any:
    """Recursively convert a canonicalized config dict back to a dataclass instance."""
    if not is_dataclass(cls):
        return data

    # Use get_type_hints to resolve string annotations (from __future__ import annotations)
    type_hints = get_type_hints(cls)

    kwargs: dict[str, Any] = {}
    for f in fields(cls):
        if f.name not in data:
            continue
        value = data[f.name]
        field_type = type_hints.get(f.name, f.type)
        kwargs[f.name] = _convert_config_value(value, field_type)

    return cls(**kwargs)


def load_snapshot(path: str | Path) -> Simulation:
    """Load a simulation from a gzip-compressed JSON snapshot file.

    Args:
        path: File path of the snapshot to load.

    Returns:
        A restored Simulation instance.

    Raises:
        ValueError: If the schema version is unknown or unsupported.
        FileNotFoundError: If the file does not exist.
        json.JSONDecodeError: If the file contains invalid JSON.
    """
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(f"Snapshot file not found: {path}")

    with gzip.open(path, "rt", encoding="utf-8") as f:
        data = json.load(f)

    # Validate schema version before any reconstruction
    schema_version = data.get("schema_version")
    if schema_version != SNAPSHOT_SCHEMA_VERSION:
        raise ValueError(
            f"Unsupported snapshot schema version: {schema_version}. "
            f"Expected {SNAPSHOT_SCHEMA_VERSION}."
        )

    # Reconstruct config from canonical dict
    config_dict = data["config"]
    config = _dict_to_dataclass(config_dict, EidolonConfig)

    # Reconstruct world
    world_data = data["world"]
    world = World(width=world_data["width"], height=world_data["height"])

    for y, row in enumerate(world_data["tiles"]):
        for x, tile_data in enumerate(row):
            tile = world.tiles[y][x]
            biome_name = tile_data.get("biome")
            tile.biome = Biome[biome_name] if biome_name else None
            tile.elevation = tile_data["elevation"]
            tile.temperature = tile_data["temperature"]
            tile.moisture = tile_data["moisture"]
            flora_name = tile_data.get("flora")
            tile.flora = FloraType[flora_name] if flora_name else None
            deco_name = tile_data.get("decoration")
            tile.decoration = DecorationType[deco_name] if deco_name else None
            tile.food = tile_data["food"]
            tile.food_capacity = tile_data["food_capacity"]
            tile.food_growth_rate = tile_data["food_growth_rate"]

    # Reconstruct agents
    agents: list[Agent] = []
    for agent_data in data["agents"]:
        phenotype = Phenotype(
            vision_radius=agent_data["phenotype"]["vision_radius"],
            metabolic_rate=agent_data["phenotype"]["metabolic_rate"],
            feeding_efficiency=agent_data["phenotype"]["feeding_efficiency"],
            sex=Sex[agent_data["phenotype"]["sex"]],
        )

        identity = AgentIdentity(
            agent_id=agent_data["identity"]["agent_id"],
            birth_tick=agent_data["identity"]["birth_tick"],
            parent_ids=tuple(agent_data["identity"]["parent_ids"]),
            generation=agent_data["identity"]["generation"],
        )

        recent_positions = deque(
            [
                Position(p[0], p[1])
                for p in agent_data["recent_positions"]
            ],
            maxlen=config.population.recent_memory_size,
        )

        agent = Agent(
            id=agent_data["agent_id"],
            position=Position(
                agent_data["position_x"],
                agent_data["position_y"],
            ),
            energy=agent_data["energy"],
            hunger=agent_data["hunger"],
            age=agent_data["age"],
            phenotype=phenotype,
            recent_positions=recent_positions,
            alive=agent_data["alive"],
            last_reproduction_tick=agent_data["last_reproduction_tick"],
            identity=identity,
            config=config,
            reproductive_drive=agent_data["reproductive_drive"],
        )
        agents.append(agent)

    # Restore RNG streams
    rng_streams = RngStreams(config.run.seed)
    rng_states_raw = data["rng_states"]
    rng_states: dict[str, Any] = {}
    for name in RngStreamName.all_streams():
        if name in rng_states_raw:
            rng_states[name] = _deserialize_rng_state(rng_states_raw[name])
    rng_streams.set_all_states(rng_states)

    # Restore clock
    clock = SimulationClock()
    clock.tick = data["tick"]

    # Restore population lifecycle
    lifecycle_data = data["population_lifecycle"]
    population_lifecycle = PopulationLifecycle(
        initial_population=lifecycle_data["initial_population"],
        births=lifecycle_data["births"],
        deaths=lifecycle_data.get("deaths", 0),
        reproduction_attempts=lifecycle_data["reproduction_attempts"],
        successful_matings=lifecycle_data["successful_matings"],
        mutation_events=lifecycle_data["mutation_events"],
    )

    return Simulation(
        world=world,
        agents=agents,
        clock=clock,
        seed=config.run.seed,
        config=config,
        rng_streams=rng_streams,
        next_agent_id=data["next_agent_id"],
        population_lifecycle=population_lifecycle,
    )