from eidolon.generation.vegetation_density import (
    calculate_vegetation_density,
)
from eidolon.world.biome import Biome
from eidolon.world.tile import Tile


def test_density(
    biome: Biome,
    temperature: float,
    moisture: float,
) -> None:

    tile = Tile(
        biome=biome,
        temperature=temperature,
        moisture=moisture,
    )

    density = calculate_vegetation_density(tile)

    print(
        f"{biome.name:8} "
        f"temperature={temperature:.2f} "
        f"moisture={moisture:.2f} "
        f"density={density:.3f}"
    )


def main() -> None:

    test_density(
        Biome.FOREST,
        0.55,
        0.90,
    )

    test_density(
        Biome.FOREST,
        0.20,
        0.90,
    )

    test_density(
        Biome.GRASS,
        0.55,
        0.80,
    )

    test_density(
        Biome.DESERT,
        0.90,
        0.20,
    )

    test_density(
        Biome.TUNDRA,
        0.30,
        0.50,
    )

    test_density(
        Biome.WATER,
        0.50,
        1.00,
    )


if __name__ == "__main__":
    main()