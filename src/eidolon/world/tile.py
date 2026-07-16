from dataclasses import dataclass
from eidolon.world.terrain import Terrain

@dataclass
class Tile:
    food: float = 0.0
    