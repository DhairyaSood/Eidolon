"""Run experiments and simulations without the UI, keeping results.

Usage: python -m eidolon.run --seed 1 --ticks 5000 --config configs/default.toml --out results/run1 --sample-every 10 --override vegetation.flora_spread_probability=0.02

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
import sys
from pathlib import Path

from eidolon.config import EidolonConfig, config_to_dict
from eidolon.experiments.checkpoint import Checkpoint
from eidolon.experiments.scenario import build_initial_simulation
from eidolon.persistence.snapshot import save_snapshot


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
    
    # Build config
    config = EidolonConfig()
    
    # Note: TOML config loading not yet implemented - using defaults
    if args.config:
        print(f"Warning: TOML config loading not implemented, using defaults. Config file: {args.config}")
    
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
    
    # Run simulation
    metrics = {
        "tick": [],
        "population": [],
        "total_food": [],
        "avg_energy": [],
        "births": [],
        "deaths": [],
    }
    
    event_log = []
    
    for tick in range(args.ticks):
        sim.step()
        
        # Record events from simulation's event log if available
        if sim.event_log is not None:
            for event in list(sim.event_log.events):
                event_log.append({
                    "tick": event.tick,
                    "kind": event.kind.value,
                    "agent_ids": list(event.agent_ids),
                    "position": {"x": event.position.x, "y": event.position.y} if event.position else None,
                })
        
        # Sample metrics
        if sim.clock.tick % args.sample_every == 0:
            metrics["tick"].append(sim.clock.tick)
            metrics["population"].append(len([a for a in sim.agents if a.alive]))
            metrics["total_food"].append(sum(tile.food for row in sim.world.tiles for tile in row))
            alive_agents = [a for a in sim.agents if a.alive]
            metrics["avg_energy"].append(sum(a.energy for a in alive_agents) / len(alive_agents) if alive_agents else 0.0)
            metrics["births"].append(sim.population_lifecycle.births)
            metrics["deaths"].append(sim.population_lifecycle.deaths)
    
    # Save configuration
    with open(out_dir / "config.json", "w") as f:
        json.dump(config_to_dict(config), f, indent=2)
    
    # Save metrics
    with open(out_dir / "metrics.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(metrics.keys())
        writer.writerows(zip(*metrics.values()))
    
    # Save events
    with open(out_dir / "events.jsonl", "w") as f:
        for event in event_log:
            f.write(json.dumps(event) + "\n")
    
    # Save final snapshot using the snapshot module
    save_snapshot(sim, out_dir / "final_snapshot.json.gz")
    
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