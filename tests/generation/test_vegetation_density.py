import pytest

from eidolon.config import CONFIG
from eidolon.generation.vegetation_density import (
    calculate_vegetation_density,
)
from eidolon.world.biome import Biome
from eidolon.world.tile import Tile


@pytest.mark.parametrize(
    (
        "biome",
        "temperature",
        "moisture",
        "expected_density",
    ),
    [
        (
            Biome.FOREST,
            0.55,
            0.90,
            0.63,
        ),
        (
            Biome.FOREST,
            0.20,
            0.90,
            0.4095,
        ),
        (
            Biome.GRASS,
            0.55,
            0.80,
            0.36,
        ),
        (
            Biome.DESERT,
            0.90,
            0.20,
            0.0195,
        ),
        (
            Biome.TUNDRA,
            0.30,
            0.50,
            0.0375,
        ),
        (
            Biome.WATER,
            0.50,
            1.00,
            0.0,
        ),
    ],
)
def test_calculate_vegetation_density(
    biome: Biome,
    temperature: float,
    moisture: float,
    expected_density: float,
) -> None:
    tile = Tile(
        biome=biome,
        temperature=temperature,
        moisture=moisture,
    )

    density = calculate_vegetation_density(
        tile
    )

    assert density == pytest.approx(
        expected_density
    )


def test_global_density_multiplier_changes_result(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tile = Tile(
        biome=Biome.GRASS,
        temperature=0.55,
        moisture=0.8,
    )

    baseline = calculate_vegetation_density(
        tile
    )

    monkeypatch.setattr(
        CONFIG.vegetation,
        "global_vegetation_density_multiplier",
        0.5,
    )

    reduced = calculate_vegetation_density(
        tile
    )

    assert reduced == pytest.approx(
        baseline * 0.5
    )