from dataclasses import dataclass

from eidolon.world.biome import Biome
from eidolon.world.decoration import DecorationType


@dataclass(frozen=True)
class DecorationRule:
    decoration: DecorationType
    weight: float
    density: float

    min_temperature: float
    max_temperature: float

    min_moisture: float
    max_moisture: float


DECORATION_RULES: dict[Biome, list[DecorationRule]] = {

    Biome.GRASS: [
        DecorationRule(
            decoration=DecorationType.FLOWER_1,
            weight=3.0,
            density=0.20,
            min_temperature=0.35,
            max_temperature=0.90,
            min_moisture=0.30,
            max_moisture=0.90,
        ),
        DecorationRule(
            decoration=DecorationType.FLOWER_2,
            weight=2.0,
            density=0.15,
            min_temperature=0.40,
            max_temperature=0.85,
            min_moisture=0.35,
            max_moisture=0.85,
        ),
        DecorationRule(
            decoration=DecorationType.FLOWER_3,
            weight=2.0,
            density=0.12,
            min_temperature=0.35,
            max_temperature=0.80,
            min_moisture=0.40,
            max_moisture=0.90,
        ),
        DecorationRule(
            decoration=DecorationType.PEBBLE,
            weight=2.0,
            density=0.10,
            min_temperature=0.00,
            max_temperature=1.00,
            min_moisture=0.00,
            max_moisture=1.00,
        ),
        DecorationRule(
            decoration=DecorationType.PEBBLES,
            weight=1.0,
            density=0.06,
            min_temperature=0.00,
            max_temperature=1.00,
            min_moisture=0.00,
            max_moisture=1.00,
        ),
    ],

    Biome.FOREST: [
        DecorationRule(
            decoration=DecorationType.FLOWER_1,
            weight=2.0,
            density=0.12,
            min_temperature=0.30,
            max_temperature=0.85,
            min_moisture=0.45,
            max_moisture=1.00,
        ),
        DecorationRule(
            decoration=DecorationType.FLOWER_2,
            weight=2.0,
            density=0.10,
            min_temperature=0.35,
            max_temperature=0.80,
            min_moisture=0.50,
            max_moisture=1.00,
        ),
        DecorationRule(
            decoration=DecorationType.FLOWER_3,
            weight=1.0,
            density=0.08,
            min_temperature=0.30,
            max_temperature=0.75,
            min_moisture=0.55,
            max_moisture=1.00,
        ),
        DecorationRule(
            decoration=DecorationType.PEBBLES,
            weight=2.0,
            density=0.10,
            min_temperature=0.00,
            max_temperature=1.00,
            min_moisture=0.00,
            max_moisture=1.00,
        ),
        DecorationRule(
            decoration=DecorationType.ROCK_1,
            weight=1.0,
            density=0.04,
            min_temperature=0.00,
            max_temperature=1.00,
            min_moisture=0.00,
            max_moisture=1.00,
        ),
        DecorationRule(
            decoration=DecorationType.ROCK_2,
            weight=1.0,
            density=0.03,
            min_temperature=0.00,
            max_temperature=1.00,
            min_moisture=0.00,
            max_moisture=1.00,
        ),
    ],

    Biome.DESERT: [
        DecorationRule(
            decoration=DecorationType.PEBBLE,
            weight=2.0,
            density=0.08,
            min_temperature=0.60,
            max_temperature=1.00,
            min_moisture=0.00,
            max_moisture=0.50,
        ),
        DecorationRule(
            decoration=DecorationType.PEBBLES,
            weight=1.0,
            density=0.05,
            min_temperature=0.60,
            max_temperature=1.00,
            min_moisture=0.00,
            max_moisture=0.45,
        ),
        DecorationRule(
            decoration=DecorationType.ROCK_1,
            weight=2.0,
            density=0.04,
            min_temperature=0.60,
            max_temperature=1.00,
            min_moisture=0.00,
            max_moisture=0.40,
        ),
        DecorationRule(
            decoration=DecorationType.ROCK_2,
            weight=1.0,
            density=0.03,
            min_temperature=0.60,
            max_temperature=1.00,
            min_moisture=0.00,
            max_moisture=0.40,
        ),
    ],

    Biome.TUNDRA: [
        DecorationRule(
            decoration=DecorationType.PEBBLE_WITH_SNOW,
            weight=2.0,
            density=0.08,
            min_temperature=0.00,
            max_temperature=0.35,
            min_moisture=0.15,
            max_moisture=1.00,
        ),
        DecorationRule(
            decoration=DecorationType.PEBBLES_WITH_SNOW,
            weight=2.0,
            density=0.06,
            min_temperature=0.00,
            max_temperature=0.35,
            min_moisture=0.15,
            max_moisture=1.00,
        ),
        DecorationRule(
            decoration=DecorationType.ROCK_WITH_SNOW,
            weight=1.0,
            density=0.04,
            min_temperature=0.00,
            max_temperature=0.30,
            min_moisture=0.10,
            max_moisture=1.00,
        ),
    ],

    Biome.WATER: [],
}