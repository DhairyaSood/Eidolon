from __future__ import annotations

from eidolon.config import CONFIG, EidolonConfig
from eidolon.world.biome import Biome


class BiomeClassifier:
    def __init__(
        self,
        config: EidolonConfig | None = None,
        sea_level: float | None = None,
        tundra_temperature: float | None = None,
        desert_temperature: float | None = None,
        desert_moisture: float | None = None,
        forest_moisture: float | None = None,
    ):
        biome_config = (config or CONFIG).biome
        self.sea_level = biome_config.sea_level if sea_level is None else sea_level
        self.tundra_temperature = (
            biome_config.tundra_temperature
            if tundra_temperature is None
            else tundra_temperature
        )
        self.desert_temperature = (
            biome_config.desert_temperature
            if desert_temperature is None
            else desert_temperature
        )
        self.desert_moisture = (
            biome_config.desert_moisture
            if desert_moisture is None
            else desert_moisture
        )
        self.forest_moisture = (
            biome_config.forest_moisture
            if forest_moisture is None
            else forest_moisture
        )

    def classify(self, elevation: float, temperature: float, moisture: float) -> Biome:
        if elevation < self.sea_level:
            return Biome.WATER
        if temperature < self.tundra_temperature:
            return Biome.TUNDRA
        if temperature > self.desert_temperature and moisture < self.desert_moisture:
            return Biome.DESERT
        if moisture > self.forest_moisture:
            return Biome.FOREST
        return Biome.GRASS
