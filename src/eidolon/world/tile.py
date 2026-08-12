from dataclasses import dataclass
from eidolon.world.biome import Biome


@dataclass(slots=True)
class Tile:
    biome: Biome
    elevation: float
    temperature: float
    moisture: float
    
    food: float = 0.0