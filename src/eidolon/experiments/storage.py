"""Experiment storage: save and load experiment results.

Provides classes and functions for saving and loading experiment results,
including metrics, events, and snapshots.
"""

from __future__ import annotations

import csv
import gzip
import json
from pathlib import Path
from typing import Any, Dict, List, Optional


class RunResult:
    """Result of a single experiment run."""
    
    def __init__(
        self,
        run_id: str,
        seed: int,
        config: dict,
        metrics: dict,
        events: List[dict],
        snapshot: Optional[dict] = None,
    ):
        self.run_id = run_id
        self.seed = seed
        self.config = config
        self.metrics = metrics
        self.events = events
        self.snapshot = snapshot
        self.status = "completed"
    
    def save(self, dir_path: str | Path) -> None:
        """Save the run result to disk."""
        dir_path = Path(dir_path)
        dir_path.mkdir(parents=True, exist_ok=True)
        
        # Save config
        with open(dir_path / "config.json", "w") as f:
            json.dump(self.config, f, indent=2, default=str)
        
        # Save metrics
        with open(dir_path / "metrics.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(self.metrics.keys())
            writer.writerows(zip(*self.metrics.values()))
        
        # Save events
        with open(dir_path / "events.jsonl", "w") as f:
            for event in self.events:
                f.write(json.dumps(event) + "\n")
        
        # Save snapshot if available
        if self.snapshot is not None:
            with gzip.open(dir_path / "final_snapshot.json.gz", "wt") as f:
                json.dump(self.snapshot, f)
        
        # Save summary
        summary = {
            "final_tick": self.metrics.get("tick", [0])[-1] if self.metrics.get("tick") else 0,
            "final_population": len(self.metrics.get("population", [0])) if self.metrics.get("population") else 0,
            "total_births": self.metrics.get("births", [0])[-1] if "births" in self.metrics else 0,
            "total_deaths": self.metrics.get("deaths", [0])[-1] if "deaths" in self.metrics else 0,
            "total_food_final": self.metrics.get("total_food", [0])[-1] if "total_food" in self.metrics else 0,
        }
        with open(dir_path / "summary.json", "w") as f:
            json.dump(summary, f, indent=2)
    
    @classmethod
    def load(cls, dir_path: str | Path) -> "RunResult":
        """Load a run result from disk."""
        dir_path = Path(dir_path)
        
        with open(dir_path / "config.json", "r") as f:
            config = json.load(f)
        
        metrics = {}
        with open(dir_path / "metrics.csv", "r") as f:
            reader = csv.reader(f)
            headers = next(reader)
            for row in reader:
                for i, header in enumerate(headers):
                    if header not in metrics:
                        metrics[header] = []
                    metrics[header].append(float(row[i]) if row[i] else 0.0)
        
        events = []
        with open(dir_path / "events.jsonl", "r") as f:
            for line in f:
                event = json.loads(line.strip())
                events.append(event)
        
        snapshot = None
        try:
            with gzip.open(dir_path / "final_snapshot.json.gz", "rt") as f:
                snapshot = json.load(f)
        except (FileNotFoundError, gzip.BadGzipFile):
            pass
        
        # Parse run_id from directory name or config
        run_id = dir_path.name
        
        return cls(
            run_id=run_id,
            seed=config.get("run", {}).get("seed", 0),
            config=config,
            metrics=metrics,
            events=events,
            snapshot=snapshot,
        )


def aggregate_results(result_dir: str | Path) -> dict:
    """Aggregate results from multiple runs.
    
    Parameters
    ----------
    result_dir : str or Path
        Directory containing run result subdirectories
    
    Returns
    -------
    dict : Aggregated metrics across all runs
    """
    result_dir = Path(result_dir)
    aggregated = {}
    
    for run_dir in result_dir.iterdir():
        if run_dir.is_dir() and (run_dir / "summary.json").exists():
            with open(run_dir / "summary.json", "r") as f:
                summary = json.load(f)
            
            for key, value in summary.items():
                if key not in aggregated:
                    aggregated[key] = []
                aggregated[key].append(value)
    
    return aggregated