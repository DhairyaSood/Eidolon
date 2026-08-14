from dataclasses import dataclass

from eidolon.world.biome import Biome
from eidolon.world.decoration import DecorationType
from eidolon.world.flora import FloraType


@dataclass
class Tile:
    biome: Biome | None = None

    elevation: float = 0.0
    temperature: float = 0.0
    moisture: float = 0.0

    flora: FloraType | None = None

    decoration: DecorationType | None = None

    food: float = 0.0
    food_capacity: float = 0.0
    food_growth_rate: float = 0.0