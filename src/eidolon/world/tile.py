from dataclasses import dataclass

from eidolon.world.biome import Biome


@dataclass
class Tile:
    biome: Biome | None = None
    elevation: float = 0.0
    temperature: float = 0.0
    moisture: float = 0.0
    food: float = 0.0