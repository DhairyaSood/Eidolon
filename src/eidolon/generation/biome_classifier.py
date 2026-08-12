from eidolon.world.biome import Biome


class BiomeClassifier:

    def __init__(
        self,
        sea_level: float = 0.40,
        tundra_temperature: float = 0.20,
        desert_temperature: float = 0.60,
        desert_moisture: float = 0.40,
        forest_moisture: float = 0.60,
    ):
        self.sea_level = sea_level
        self.tundra_temperature = tundra_temperature
        self.desert_temperature = desert_temperature
        self.desert_moisture = desert_moisture
        self.forest_moisture = forest_moisture

    def classify(
        self,
        elevation: float,
        temperature: float,
        moisture: float,
    ) -> Biome:

        # Below sea level becomes water.
        if elevation < self.sea_level:
            return Biome.WATER

        # Extremely cold regions become tundra.
        if temperature < self.tundra_temperature:
            return Biome.TUNDRA

        # Hot and dry regions become desert.
        if (
            temperature > self.desert_temperature
            and moisture < self.desert_moisture
        ):
            return Biome.DESERT

        # Warm/wet regions become forest.
        if moisture > self.forest_moisture:
            return Biome.FOREST

        # Remaining land becomes grass.
        return Biome.GRASS