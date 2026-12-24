"""World field arrays backed by NumPy.

This module provides NumPy-backed storage for world layers, enabling
vectorized operations for better performance at scale.
"""

from __future__ import annotations

import numpy as np
from typing import TYPE_CHECKING

from eidolon.world.biome import Biome
from eidolon.world.decoration import DecorationType
from eidolon.world.flora import FloraType

if TYPE_CHECKING:
    from eidolon.world.world import World


class WorldFields:
    """NumPy-backed world layers for efficient vectorized operations.
    
    Each layer is stored as a 2D array indexed [y, x]:
    - food: float64 - current food amount
    - capacity: float64 - food capacity
    - growth_rate: float64 - food regeneration rate
    - flora_type: int8 - flora type (-1 for none)
    - decoration_type: int8 - decoration type (-1 for none)
    - biome: int8 - biome type (-1 for no biome)
    - elevation: float32
    - temperature: float32
    - moisture: float32
    """
    
    def __init__(self, width: int, height: int):
        """Initialize world fields with given dimensions.
        
        Args:
            width: World width in tiles
            height: World height in tiles
        """
        if width <= 0 or height <= 0:
            raise ValueError("World dimensions must be positive integers")
        
        self.width = width
        self.height = height
        
        # Float64 arrays for food-related data (precision for simulation)
        self.food = np.zeros((height, width), dtype=np.float64)
        self.capacity = np.zeros((height, width), dtype=np.float64)
        self.growth_rate = np.zeros((height, width), dtype=np.float64)
        
        # Int8 arrays for discrete types (use -1 for "none")
        self.flora_type = np.full((height, width), -1, dtype=np.int8)
        self.decoration_type = np.full((height, width), -1, dtype=np.int8)
        self.biome = np.full((height, width), -1, dtype=np.int8)
        
        # Float32 arrays for environmental data
        self.elevation = np.zeros((height, width), dtype=np.float32)
        self.temperature = np.zeros((height, width), dtype=np.float32)
        self.moisture = np.zeros((height, width), dtype=np.float32)
    
    @property
    def shape(self) -> tuple[int, int]:
        """Return the (height, width) shape of the arrays."""
        return self.food.shape
    
    def has_flora(self, y: int, x: int) -> bool:
        """Check if a tile has flora."""
        return self.flora_type[y, x] >= 0
    
    def has_decoration(self, y: int, x: int) -> bool:
        """Check if a tile has decoration."""
        return self.decoration_type[y, x] >= 0
    
    def get_flora_type(self, y: int, x: int) -> FloraType | None:
        """Get the flora type at a position."""
        ft = self.flora_type[y, x]
        return FloraType(ft) if ft >= 0 else None
    
    def get_decoration_type(self, y: int, x: int) -> DecorationType | None:
        """Get the decoration type at a position."""
        dt = self.decoration_type[y, x]
        return DecorationType(dt) if dt >= 0 else None
    
    def get_biome(self, y: int, x: int) -> Biome | None:
        """Get the biome at a position."""
        b = self.biome[y, x]
        return Biome(b) if b >= 0 else None