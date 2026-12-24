"""Persistent occupancy grid backed by NumPy for efficient spatial queries.

This module provides an `OccupancyGrid` to track agent positions on the world grid
without rebuilding indices every tick.
"""

from __future__ import annotations

import numpy as np
from typing import TYPE_CHECKING, Iterator

if TYPE_CHECKING:
    from eidolon.world.position import Position


class OccupancyGrid:
    """An array-backed occupancy grid storing agent IDs at [y, x]."""

    def __init__(self, width: int, height: int):
        if width <= 0 or height <= 0:
            raise ValueError("Occupancy grid dimensions must be positive integers.")
        self.width = width
        self.height = height
        # -1 indicates an empty tile, otherwise stores agent ID (int32)
        self.grid = np.full((height, width), -1, dtype=np.int32)

    def is_free(self, x: int, y: int) -> bool:
        """Check if a coordinate is within bounds and unoccupied."""
        if not (0 <= x < self.width and 0 <= y < self.height):
            return False
        return self.grid[y, x] == -1

    def occupant(self, x: int, y: int) -> int:
        """Return the agent ID occupying (x, y), or -1 if empty/out of bounds."""
        if not (0 <= x < self.width and 0 <= y < self.height):
            return -1
        return int(self.grid[y, x])

    def set_occupant(self, x: int, y: int, agent_id: int) -> None:
        """Set the occupant at (x, y)."""
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError(f"Position ({x}, {y}) is out of grid bounds.")
        self.grid[y, x] = np.int32(agent_id)

    def clear(self, x: int, y: int) -> None:
        """Clear the occupant at (x, y)."""
        if 0 <= x < self.width and 0 <= y < self.height:
            self.grid[y, x] = -1

    def move_agent(self, agent_id: int, old_x: int, old_y: int, new_x: int, new_y: int) -> None:
        """Atomically move an agent from old position to new position."""
        if self.occupant(old_x, old_y) == agent_id:
            self.clear(old_x, old_y)
        self.set_occupant(new_x, new_y, agent_id)

    def neighbors(self, x: int, y: int, radius: int = 1) -> list[int]:
        """Return IDs of occupants in the Chebyshev neighborhood, sorted by agent ID for determinism."""
        x0 = max(0, x - radius)
        x1 = min(self.width, x + radius + 1)
        y0 = max(0, y - radius)
        y1 = min(self.height, y + radius + 1)

        subgrid = self.grid[y0:y1, x0:x1]
        occupants = subgrid[subgrid >= 0]
        if occupants.size == 0:
            return []
        
        # Return unique sorted occupant IDs for determinism
        unique_ids = np.unique(occupants)
        return [int(aid) for aid in unique_ids if aid != self.occupant(x, y)]
