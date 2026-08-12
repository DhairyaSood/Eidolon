from eidolon.world.tile import Tile
from eidolon.world.position import Position
import random


class World:
    def __init__(self, width: int, height: int):
        if (width <= 0) or (height <= 0):
            raise ValueError("world height and width must be positive integers.")
        self.width = width
        self.height = height
        self.tiles = [
            [Tile() for _ in range(width)]
            for _ in range(height)
        ]
        
    def is_inside(self, position: Position) -> bool:
        """
        Returns True if the given position lies within the world boundaries
        """
        
        return (
            0 <= position.x < self.width
            and
            0 <= position.y < self.height
        )
        
    def get_tile(self, position: Position) -> Tile:
        """
        Returns the tile at the given position.
        Raises an exception if the position is outside the world.
        """
        
        if not self.is_inside(position):
            raise ValueError(
                f"Position {position} is outside the world."
            )
            
        return self.tiles[position.y][position.x]
    
    def spawn_food(self, amount: float, position: Position):
        tile = self.get_tile(position)
        tile.food += amount