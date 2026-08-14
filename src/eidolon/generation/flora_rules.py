from dataclasses import dataclass

from eidolon.world.biome import Biome
from eidolon.world.flora import FloraType


@dataclass(frozen=True)
class FloraRule:
    flora: FloraType

    weight: float
    density: float

    min_temperature: float
    max_temperature: float

    min_moisture: float
    max_moisture: float

    food_capacity: float
    food_growth_rate: float

    initial_fill_min: float
    initial_fill_max: float


FLORA_RULES: dict[Biome, list[FloraRule]] = {

    Biome.FOREST: [
        FloraRule(
            flora=FloraType.TREE_1,
            weight=4.0,
            density=0.25,
            min_temperature=0.35,
            max_temperature=0.90,
            min_moisture=0.45,
            max_moisture=1.00,
            food_capacity=10.0,
            food_growth_rate=0.05,
            initial_fill_min=0.70,
            initial_fill_max=1.00,
        ),

        FloraRule(
            flora=FloraType.TREE_2,
            weight=3.0,
            density=0.18,
            min_temperature=0.30,
            max_temperature=0.85,
            min_moisture=0.50,
            max_moisture=1.00,
            food_capacity=10.0,
            food_growth_rate=0.04,
            initial_fill_min=0.65,
            initial_fill_max=0.95,
        ),

        FloraRule(
            flora=FloraType.BUSH,
            weight=3.0,
            density=0.30,
            min_temperature=0.30,
            max_temperature=0.95,
            min_moisture=0.35,
            max_moisture=1.00,
            food_capacity=5.0,
            food_growth_rate=0.08,
            initial_fill_min=0.60,
            initial_fill_max=0.95,
        ),

        FloraRule(
            flora=FloraType.MUSHROOM,
            weight=2.0,
            density=0.12,
            min_temperature=0.20,
            max_temperature=0.75,
            min_moisture=0.60,
            max_moisture=1.00,
            food_capacity=3.0,
            food_growth_rate=0.10,
            initial_fill_min=0.50,
            initial_fill_max=0.90,
        ),
    ],

    Biome.GRASS: [
        FloraRule(
            flora=FloraType.TREE_1,
            weight=1.5,
            density=0.10,
            min_temperature=0.35,
            max_temperature=0.90,
            min_moisture=0.35,
            max_moisture=0.85,
            food_capacity=10.0,
            food_growth_rate=0.04,
            initial_fill_min=0.65,
            initial_fill_max=0.95,
        ),

        FloraRule(
            flora=FloraType.TREE_2,
            weight=1.0,
            density=0.07,
            min_temperature=0.40,
            max_temperature=0.85,
            min_moisture=0.40,
            max_moisture=0.80,
            food_capacity=10.0,
            food_growth_rate=0.035,
            initial_fill_min=0.60,
            initial_fill_max=0.90,
        ),

        FloraRule(
            flora=FloraType.BUSH,
            weight=4.0,
            density=0.25,
            min_temperature=0.25,
            max_temperature=0.95,
            min_moisture=0.25,
            max_moisture=0.85,
            food_capacity=5.0,
            food_growth_rate=0.08,
            initial_fill_min=0.60,
            initial_fill_max=0.95,
        ),

        FloraRule(
            flora=FloraType.MUSHROOM,
            weight=1.0,
            density=0.08,
            min_temperature=0.25,
            max_temperature=0.75,
            min_moisture=0.55,
            max_moisture=1.00,
            food_capacity=3.0,
            food_growth_rate=0.08,
            initial_fill_min=0.50,
            initial_fill_max=0.90,
        ),
    ],

    Biome.DESERT: [
        FloraRule(
            flora=FloraType.CACTUS_1,
            weight=4.0,
            density=0.15,
            min_temperature=0.65,
            max_temperature=1.00,
            min_moisture=0.00,
            max_moisture=0.45,
            food_capacity=4.0,
            food_growth_rate=0.025,
            initial_fill_min=0.55,
            initial_fill_max=0.90,
        ),

        FloraRule(
            flora=FloraType.CACTUS_2,
            weight=3.0,
            density=0.10,
            min_temperature=0.70,
            max_temperature=1.00,
            min_moisture=0.00,
            max_moisture=0.40,
            food_capacity=4.0,
            food_growth_rate=0.02,
            initial_fill_min=0.50,
            initial_fill_max=0.85,
        ),
    ],

    Biome.TUNDRA: [
        FloraRule(
            flora=FloraType.BUSH,
            weight=2.0,
            density=0.08,
            min_temperature=0.10,
            max_temperature=0.45,
            min_moisture=0.25,
            max_moisture=0.80,
            food_capacity=3.0,
            food_growth_rate=0.025,
            initial_fill_min=0.45,
            initial_fill_max=0.80,
        ),
    ],

    Biome.WATER: [],
}