from eidolon.generation.noise_generator import NoiseGenerator
from eidolon.generation.noise_map import NoiseMap


class WorldGenerator:

    def __init__(self, seed: int):
        self.seed = seed
        self.noise_generator = NoiseGenerator(seed)

    def generate_elevation(self, width: int, height: int) -> NoiseMap:
        elevation_map = NoiseMap(width, height)

        self.noise_generator.generate(
            elevation_map,
            scale=100.0,
            octaves=4,
            persistence=0.5,
            lacunarity=2.0,
        )

        return elevation_map

    def generate_temperature(self, width: int, height: int) -> NoiseMap:
        temperature_map = NoiseMap(width, height)

        self.noise_generator.generate(
            temperature_map,
            scale=150.0,
            octaves=3,
            persistence=0.5,
            lacunarity=2.0,
        )

        return temperature_map

    def generate_moisture(self, width: int, height: int) -> NoiseMap:
        moisture_map = NoiseMap(width, height)

        self.noise_generator.generate(
            moisture_map,
            scale=120.0,
            octaves=3,
            persistence=0.5,
            lacunarity=2.0,
        )

        return moisture_map