from __future__ import annotations

from dataclasses import dataclass

from eidolon.agents.phenotype import Phenotype
from eidolon.config import EidolonConfig


@dataclass(frozen=True, slots=True)
class PhysiologicalEffects:
    """Derived physiological effects for a simulation update."""

    energy_expenditure: float
    hunger_increase: float


class Physiology:
    """Calculate phenotype-dependent physiological effects."""

    @staticmethod
    def calculate_effects(
        phenotype: Phenotype,
        config: EidolonConfig,
        *,
        delta_time: float = 1.0,
    ) -> PhysiologicalEffects:
        if delta_time < 0.0:
            raise ValueError(
                "delta_time cannot be negative."
            )

        needs = config.needs

        return PhysiologicalEffects(
            energy_expenditure=(
                needs.energy_drain_per_tick
                * phenotype.metabolic_rate
                * delta_time
            ),
            hunger_increase=(
                needs.hunger_increase_per_tick
                * delta_time
            ),
        )

    @staticmethod
    def calculate_food_energy(
        phenotype: Phenotype,
        config: EidolonConfig,
        food_amount: float,
    ) -> float:
        if food_amount < 0.0:
            raise ValueError(
                "food_amount cannot be negative."
            )

        return (
            food_amount
            * config.needs.energy_per_food
            * phenotype.feeding_efficiency
        )

    @staticmethod
    def calculate_food_hunger_reduction(
        phenotype: Phenotype,
        config: EidolonConfig,
        food_amount: float,
    ) -> float:
        if food_amount < 0.0:
            raise ValueError(
                "food_amount cannot be negative."
            )

        return (
            food_amount
            * config.needs.hunger_reduction_per_food
            * phenotype.feeding_efficiency
        )