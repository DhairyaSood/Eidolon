from noise import pnoise2

from eidolon.generation.noise_map import NoiseMap


class NoiseGenerator:

    def __init__(self, seed: int):
        self.seed = seed

    def generate(
        self,
        noise_map: NoiseMap,
        scale: float = 50.0,
        octaves: int = 4,
        persistence: float = 0.5,
        lacunarity: float = 2.0,
    ) -> None:

        if scale <= 0:
            raise ValueError("Scale must be greater than zero.")

        if octaves <= 0:
            raise ValueError("Octaves must be greater than zero.")

        if not 0.0 < persistence <= 1.0:
            raise ValueError("Persistence must be between 0 and 1.")

        if lacunarity <= 0:
            raise ValueError("Lacunarity must be greater than zero.")

        for y in range(noise_map.height):
            for x in range(noise_map.width):

                noise_value = pnoise2(
                    x / scale,
                    y / scale,
                    octaves=octaves,
                    persistence=persistence,
                    lacunarity=lacunarity,
                    base=self.seed,
                )

                normalized_value = (noise_value + 1.0) / 2.0

                noise_map.set(x, y, normalized_value)