"""Run experiments and simulations without the UI, keeping results.

Usage: python -m eidolon.run --seed 1 --ticks 5000 --config configs/default.toml --out results/run1 --sample-every 10

Output folder holds:
- config.json   : full configuration dict
- metrics.csv   : tick, metric series values
- events.jsonl  : JSON lines of events
- final_snapshot.json.gz : gzip-compressed simulation snapshot
- summary.json  : summary of results
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import os
import sys
from pathlib import Path

import numpy as np

from eidolon.config import EidolonConfig
from eidolon.core.simulation import Simulation
from eidolon.core.clock import SimulationClock
from eidolon.core.rng import RngStreams
from eidolon.experiments.checkpoint import Checkpoint
from eidolon.experiments.scenario import build_initial_simulation, config_fingerprint


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Eidolon simulation headlessly")
    parser.add_argument("--seed", type=int, required=True, help="Random seed")
    parser.add_argument("--ticks", type=int, required=True, help="Number of ticks to run")
    parser.add_argument("--config", type=str, default="configs/default.toml", help="Path to config TOML file")
    parser.add_argument("--out", type=str, required=True, help="Output folder path")
    parser.add_argument("--sample-every", type=int, default=10, help="Sample metrics every N ticks")
    parser.add_argument("--override", type=str, default=[], action="append", help="Config override in dotted path format")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    
    # Load config
    config = EidolonConfig()
    config.load(args.config)
    
    # Apply overrides
    for override in args.override:
        if "." in override:
            parts = override.split(".")
            current = config
            for part in parts[:-1]:
                if not hasattr(current, part):
                    raise ValueError(f"Config has no attribute '{part}'")
                current = getattr(current, part)
            setattr(current, parts[-1], float(override.split(".")[-1]) if "." in override else int(override.split(".")[-1]))
    
    config.validate()
    config.run.seed = args.seed
    
    # Create output directory
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    
    # Build initial simulation
    sim = build_initial_simulation(config, seed=args.seed)
    sim.rng_streams = RngStreams(args.seed)
    
    # Run simulation
    metrics = {
        "tick": [],
        "population": [],
        "total_food": [],
        "avg_energy": [],
    }
    
    event_log = []
    
    for tick in range(args.ticks):
        sim.step()
        
        # Sample metrics
        if sim.clock.tick % args.sample_every == 0:
            metrics["tick"].append(sim.clock.tick)
            metrics["population"].append(len([a for a in sim.agents if a.alive]))
            metrics["total_food"].append(sum(tile.food for row in sim.world.tiles for tile in row))
            alive_agents = [a for a in sim.agents if a.alive]
            metrics["avg_energy"].append(sum(a.energy for a in alive_agents) / len(alive_agents) if alive_agents else 0.0)
        
        # Record events
        event_log.append({
            "tick": sim.clock.tick,
            "kind": "step",
        })
    
    # Save configuration
    with open(out_dir / "config.json", "w") as f:
        json.dump(config.__dict__, f, indent=2, default=str)
    
    # Save metrics
    with open(out_dir / "metrics.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(metrics.keys())
        writer.writerows(zip(*metrics.values()))
    
    # Save events
    with open(out_dir / "events.jsonl", "w") as f:
        for event in event_log:
            f.write(json.dumps(event) + "\n")
    
    # Save final snapshot
    # Note: full snapshot would need checkpoint, simplified here
    snapshot_data = {
        "tick": sim.clock.tick,
        "config": config.__dict__,
        "world": {
            "width": sim.world.width,
            "height": sim.world.height,
        },
        "agents": [
            {
                "id": a.id,
                "x": a.position.x,
                "y": a.position.y,
                "energy": float(a.energy),
                "alive": a.alive,
            }
            for a in sim.agents
        ],
    }
    with gzip.open(out_dir / "final_snapshot.json.gz", "wt") as f:
        json.dump(snapshot_data, f)
    
    # Save summary
    summary = {
        "final_tick": sim.clock.tick,
        "final_population": len([a for a in sim.agents if a.alive]),
        "total_births": sim.population_lifecycle.births,
        "total_deaths": sim.population_lifecycle.deaths,
        "total_food_final": sum(tile.food for row in sim.world.tiles for tile in row),
    }
    with open(out_dir / "summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    
    print(f"Simulation complete. Results saved to {out_dir}")


if __name__ == "__main__":
    main()