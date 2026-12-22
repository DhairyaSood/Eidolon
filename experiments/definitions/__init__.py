"""First-class Eidolon experiment definitions."""

from experiments.definitions.food_growth import EXPERIMENT as FOOD_GROWTH
from experiments.definitions.independent_replication import (
    EXPERIMENT as INDEPENDENT_REPLICATION,
)
from experiments.definitions.sexual_reproduction import EXPERIMENTS


__all__ = [
    "EXPERIMENTS",
    "FOOD_GROWTH",
    "INDEPENDENT_REPLICATION",
]