import math

from eidolon.generation.biome_classifier import BiomeClassifier
from eidolon.generation.noise_generator import NoiseGenerator
from eidolon.generation.noise_map import NoiseMap
from eidolon.world.tile import Tile
from eidolon.world.world import World


class WorldGenerator:

    def __init__(self, seed: int):
        self.seed = seed

        self.noise_generator = NoiseGenerator(seed)

        self.biome_classifier = BiomeClassifier()

    def generate_elevation(
        self,
        width: int,
        height: int,
    ) -> NoiseMap:

        elevation_map = NoiseMap(
            width,
            height,
        )

        self.noise_generator.generate(
            elevation_map,
            scale=70.0,
            octaves=4,
            persistence=0.5,
            lacunarity=2.0,
        )

        return elevation_map

    def generate_temperature(
        self,
        width: int,
        height: int,
        elevation_map: NoiseMap,
    ) -> NoiseMap:

        temperature_map = NoiseMap(
            width,
            height,
        )

        # Temperature noise provides local variation.
        temperature_noise = NoiseMap(
            width,
            height,
        )

        self.noise_generator.generate(
            temperature_noise,
            scale=150.0,
            octaves=3,
            persistence=0.5,
            lacunarity=2.0,
        )

        for y in range(height):
            for x in range(width):

                # Convert the vertical position into
                # a normalized value from 0 to 1.
                normalized_y = y / (height - 1)

                # Convert normalized position into
                # latitude from -90 to +90 degrees,
                # represented in radians.
                latitude = (
                    normalized_y - 0.5
                ) * math.pi

                # Temperature is highest near the
                # equator and lowest near the poles.
                latitude_temperature = math.cos(
                    latitude
                )

                elevation = elevation_map.get(
                    x,
                    y,
                )

                # Higher elevations are colder.
                elevation_cooling = (
                    elevation * 0.20
                )

                # Add small local temperature variation.
                noise_variation = (
                    temperature_noise.get(x, y) - 0.5
                ) * 0.20

                temperature = (
                    latitude_temperature
                    - elevation_cooling
                    + noise_variation
                )

                # Keep temperature in the normalized
                # 0 to 1 range.
                temperature = max(
                    0.0,
                    min(1.0, temperature),
                )

                temperature_map.set(
                    x,
                    y,
                    temperature,
                )

        return temperature_map

    def generate_moisture(
        self,
        width: int,
        height: int,
    ) -> NoiseMap:

        moisture_map = NoiseMap(
            width,
            height,
        )

        self.noise_generator.generate(
            moisture_map,
            scale=120.0,
            octaves=3,
            persistence=0.5,
            lacunarity=2.0,
        )

        return moisture_map

    def generate_world(
        self,
        width: int,
        height: int,
    ) -> World:

        elevation_map = self.generate_elevation(
            width,
            height,
        )

        temperature_map = self.generate_temperature(
            width,
            height,
            elevation_map,
        )

        moisture_map = self.generate_moisture(
            width,
            height,
        )

        world = World(
            width,
            height,
        )

        for y in range(height):
            for x in range(width):

                elevation = elevation_map.get(
                    x,
                    y,
                )

                temperature = temperature_map.get(
                    x,
                    y,
                )

                moisture = moisture_map.get(
                    x,
                    y,
                )

                biome = self.biome_classifier.classify(
                    elevation,
                    temperature,
                    moisture,
                )

                world.tiles[y][x] = Tile(
                    biome=biome,
                    elevation=elevation,
                    temperature=temperature,
                    moisture=moisture,
                )

        return world