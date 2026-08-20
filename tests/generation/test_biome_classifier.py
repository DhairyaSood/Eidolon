import pytest

from eidolon.generation.biome_classifier import (
    BiomeClassifier,
)
from eidolon.world.biome import Biome


def test_water_below_sea_level() -> None:
    classifier = BiomeClassifier()

    assert (
        classifier.classify(
            elevation=0.20,
            temperature=0.50,
            moisture=0.50,
        )
        == Biome.WATER
    )


def test_tundra_in_cold_region() -> None:
    classifier = BiomeClassifier()

    assert (
        classifier.classify(
            elevation=0.60,
            temperature=0.10,
            moisture=0.50,
        )
        == Biome.TUNDRA
    )


def test_desert_in_hot_dry_region() -> None:
    classifier = BiomeClassifier()

    assert (
        classifier.classify(
            elevation=0.60,
            temperature=0.90,
            moisture=0.10,
        )
        == Biome.DESERT
    )


def test_forest_in_wet_region() -> None:
    classifier = BiomeClassifier()

    assert (
        classifier.classify(
            elevation=0.60,
            temperature=0.50,
            moisture=0.80,
        )
        == Biome.FOREST
    )


def test_remaining_land_becomes_grass() -> None:
    classifier = BiomeClassifier()

    assert (
        classifier.classify(
            elevation=0.60,
            temperature=0.50,
            moisture=0.40,
        )
        == Biome.GRASS
    )


@pytest.mark.parametrize(
    "temperature",
    [
        0.0,
        0.10,
        0.19,
    ],
)
def test_temperature_below_tundra_threshold(
    temperature: float,
) -> None:
    classifier = BiomeClassifier()

    assert (
        classifier.classify(
            elevation=0.60,
            temperature=temperature,
            moisture=0.50,
        )
        == Biome.TUNDRA
    )