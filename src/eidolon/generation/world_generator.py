from __future__ import annotations

import math

from eidolon.config import CONFIG, EidolonConfig
from eidolon.generation.biome_classifier import BiomeClassifier
from eidolon.generation.noise_generator import NoiseGenerator
from eidolon.generation.noise_map import NoiseMap
from eidolon.world.tile import Tile
from eidolon.world.world import World


class WorldGenerator:
    def __init__(
        self,
        seed: int | None = None,
        biome_classifier: BiomeClassifier | None = None,
        config: EidolonConfig | None = None,
    ):
        self.config = config or CONFIG
        self.seed = self.config.run.seed if seed is None else seed
        self.noise_generator = NoiseGenerator(self.seed)
        self.biome_classifier = biome_classifier or BiomeClassifier(self.config)

    def generate_elevation(self, width: int, height: int) -> NoiseMap:
        noise_map = NoiseMap(width, height)
        settings = self.config.terrain.elevation_noise
        self.noise_generator.generate(
            noise_map,
            scale=settings.scale,
            octaves=settings.octaves,
            persistence=settings.persistence,
            lacunarity=settings.lacunarity,
        )
        return noise_map

    def generate_temperature(
        self,
        width: int,
        height: int,
        elevation_map: NoiseMap,
    ) -> NoiseMap:
        temperature_map = NoiseMap(width, height)
        local_temperature = NoiseMap(width, height)
        settings = self.config.terrain.temperature_noise
        self.noise_generator.generate(
            local_temperature,
            scale=settings.scale,
            octaves=settings.octaves,
            persistence=settings.persistence,
            lacunarity=settings.lacunarity,
        )

        for y in range(height):
            for x in range(width):
                normalized_y = y / (height - 1) if height > 1 else 0.5
                latitude = (normalized_y - 0.5) * math.pi
                latitude_temperature = math.cos(latitude)
                elevation = elevation_map.get(x, y)
                elevation_cooling = (
                    elevation * self.config.terrain.elevation_cooling_factor
                )
                local_variation = (
                    local_temperature.get(x, y) - 0.5
                ) * self.config.terrain.temperature_variation_amplitude
                temperature = latitude_temperature - elevation_cooling + local_variation
                temperature_map.set(x, y, max(0.0, min(1.0, temperature)))

        return temperature_map

    def generate_moisture(self, width: int, height: int) -> NoiseMap:
        moisture_map = NoiseMap(width, height)
        settings = self.config.terrain.moisture_noise
        self.noise_generator.generate(
            moisture_map,
            scale=settings.scale,
            octaves=settings.octaves,
            persistence=settings.persistence,
            lacunarity=settings.lacunarity,
        )
        return moisture_map

    def generate_world(
        self,
        width: int | None = None,
        height: int | None = None,
    ) -> World:
        width = self.config.world.width if width is None else width
        height = self.config.world.height if height is None else height

        elevation_map = self.generate_elevation(width, height)
        temperature_map = self.generate_temperature(width, height, elevation_map)
        moisture_map = self.generate_moisture(width, height)

        world = World(width, height)
        for y in range(height):
            for x in range(width):
                elevation = elevation_map.get(x, y)
                temperature = temperature_map.get(x, y)
                moisture = moisture_map.get(x, y)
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
