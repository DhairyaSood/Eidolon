from eidolon.config import CONFIG
from eidolon.world.biome import Biome


class BiomeClassifier:

    def __init__(
        self,
        sea_level: float | None = None,
        tundra_temperature: float | None = None,
        desert_temperature: float | None = None,
        desert_moisture: float | None = None,
        forest_moisture: float | None = None,
    ):
        config = CONFIG.biome

        self.sea_level = (
            config.sea_level
            if sea_level is None
            else sea_level
        )

        self.tundra_temperature = (
            config.tundra_temperature
            if tundra_temperature is None
            else tundra_temperature
        )

        self.desert_temperature = (
            config.desert_temperature
            if desert_temperature is None
            else desert_temperature
        )

        self.desert_moisture = (
            config.desert_moisture
            if desert_moisture is None
            else desert_moisture
        )

        self.forest_moisture = (
            config.forest_moisture
            if forest_moisture is None
            else forest_moisture
        )

    def classify(
        self,
        elevation: float,
        temperature: float,
        moisture: float,
    ) -> Biome:

        if elevation < self.sea_level:
            return Biome.WATER

        if temperature < self.tundra_temperature:
            return Biome.TUNDRA

        if (
            temperature > self.desert_temperature
            and moisture < self.desert_moisture
        ):
            return Biome.DESERT

        if moisture > self.forest_moisture:
            return Biome.FOREST

        return Biome.GRASS