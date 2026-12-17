from __future__ import annotations

import pytest

from eidolon.agents.phenotype import Phenotype
from eidolon.agents.physiology import Physiology
from eidolon.config import CONFIG


def test_metabolic_rate_changes_energy_expenditure() -> None:
    phenotype = Phenotype(
        vision_radius=2,
        metabolic_rate=1.5,
        feeding_efficiency=1.0,
    )

    effects = Physiology.calculate_effects(
        phenotype=phenotype,
        config=CONFIG,
    )

    assert effects.energy_expenditure == pytest.approx(0.75)
    assert effects.hunger_increase == pytest.approx(0.25)


def test_delta_time_scales_physiology() -> None:
    phenotype = Phenotype(
        vision_radius=2,
        metabolic_rate=2.0,
        feeding_efficiency=1.0,
    )

    effects = Physiology.calculate_effects(
        phenotype=phenotype,
        config=CONFIG,
        delta_time=2.0,
    )

    assert effects.energy_expenditure == pytest.approx(2.0)
    assert effects.hunger_increase == pytest.approx(0.5)


def test_feeding_efficiency_changes_food_energy() -> None:
    phenotype = Phenotype(
        vision_radius=2,
        metabolic_rate=1.0,
        feeding_efficiency=0.8,
    )

    energy = Physiology.calculate_food_energy(
        phenotype=phenotype,
        config=CONFIG,
        food_amount=2.0,
    )

    assert energy == pytest.approx(1.6)


def test_feeding_efficiency_changes_hunger_reduction() -> None:
    phenotype = Phenotype(
        vision_radius=2,
        metabolic_rate=1.0,
        feeding_efficiency=0.8,
    )

    reduction = (
        Physiology.calculate_food_hunger_reduction(
            phenotype=phenotype,
            config=CONFIG,
            food_amount=2.0,
        )
    )

    assert reduction == pytest.approx(1.6)


@pytest.mark.parametrize(
    "delta_time",
    (-1.0, -0.1),
)
def test_negative_delta_time_is_rejected(
    delta_time: float,
) -> None:
    phenotype = Phenotype(
        vision_radius=2,
        metabolic_rate=1.0,
        feeding_efficiency=1.0,
    )

    with pytest.raises(
        ValueError,
        match="delta_time cannot be negative",
    ):
        Physiology.calculate_effects(
            phenotype=phenotype,
            config=CONFIG,
            delta_time=delta_time,
        )