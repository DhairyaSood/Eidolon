from __future__ import annotations

import random

import pytest

from eidolon.agents.phenotype import Phenotype
from eidolon.agents.phenotype_factory import PhenotypeFactory
from eidolon.agents.sex import Sex
from eidolon.config import CONFIG


def test_phenotype_accepts_valid_values() -> None:
    phenotype = Phenotype(
        vision_radius=4,
        metabolic_rate=1.2,
        feeding_efficiency=0.85,
    )

    assert phenotype.vision_radius == 4
    assert phenotype.metabolic_rate == 1.2
    assert phenotype.feeding_efficiency == 0.85
    assert phenotype.sex is Sex.FEMALE


def test_phenotype_accepts_sex() -> None:
    phenotype = Phenotype(vision_radius=4, sex=Sex.MALE)

    assert phenotype.sex is Sex.MALE


def test_phenotype_rejects_invalid_sex() -> None:
    with pytest.raises(TypeError, match="sex must be a Sex"):
        Phenotype(vision_radius=4, sex="male")


@pytest.mark.parametrize(
    ("field", "value", "match"),
    (
        (
            "vision_radius",
            0,
            "vision_radius must be greater than zero",
        ),
        (
            "metabolic_rate",
            0.0,
            "metabolic_rate must be greater than zero",
        ),
        (
            "feeding_efficiency",
            0.0,
            "feeding_efficiency must be greater than zero",
        ),
    ),
)
def test_phenotype_rejects_invalid_values(
    field: str,
    value: float | int,
    match: str,
) -> None:
    values = {
        "vision_radius": 2,
        "metabolic_rate": 1.0,
        "feeding_efficiency": 1.0,
    }
    values[field] = value

    with pytest.raises(ValueError, match=match):
        Phenotype(**values)


def test_phenotype_rejects_non_integer_vision_radius() -> None:
    with pytest.raises(
        TypeError,
        match="vision_radius must be an integer",
    ):
        Phenotype(
            vision_radius=1.5,
            metabolic_rate=1.0,
            feeding_efficiency=1.0,
        )


def test_phenotype_is_immutable() -> None:
    phenotype = Phenotype(
        vision_radius=2,
        metabolic_rate=1.0,
        feeding_efficiency=1.0,
    )

    with pytest.raises(AttributeError):
        phenotype.metabolic_rate = 2.0


def test_phenotype_with_values_returns_new_phenotype() -> None:
    original = Phenotype(
        vision_radius=2,
        metabolic_rate=1.0,
        feeding_efficiency=1.0,
    )

    modified = original.with_values(
        metabolic_rate=1.25,
    )

    assert modified != original
    assert modified.metabolic_rate == 1.25
    assert modified.vision_radius == original.vision_radius
    assert (
        modified.feeding_efficiency
        == original.feeding_efficiency
    )
    assert original.metabolic_rate == 1.0


def test_initial_phenotype_factory_uses_configuration() -> None:
    config = CONFIG
    rng = random.Random(1234)

    phenotype = PhenotypeFactory.create_initial(
        config=config,
        rng=rng,
    )

    assert config.phenotype.vision_radius.initial_minimum <= phenotype.vision_radius <= config.phenotype.vision_radius.initial_maximum
    assert config.phenotype.metabolic_rate.initial_minimum <= phenotype.metabolic_rate <= config.phenotype.metabolic_rate.initial_maximum
    assert config.phenotype.feeding_efficiency.initial_minimum <= phenotype.feeding_efficiency <= config.phenotype.feeding_efficiency.initial_maximum


def test_initial_phenotype_factory_is_seeded() -> None:
    first = PhenotypeFactory.create_initial(
        config=CONFIG,
        rng=random.Random(1234),
    )
    second = PhenotypeFactory.create_initial(
        config=CONFIG,
        rng=random.Random(1234),
    )

    assert first == second
