from __future__ import annotations

import random
from dataclasses import replace

from eidolon.agents.mutation import mutate
from eidolon.agents.phenotype import Phenotype
from eidolon.agents.sex import Sex
from eidolon.config import CONFIG


def test_mutation_can_be_disabled_and_preserves_inherited_traits() -> None:
    phenotype = Phenotype(
        vision_radius=3,
        metabolic_rate=1.0,
        feeding_efficiency=1.0,
        sex=Sex.MALE,
    )
    config = replace(
        CONFIG,
        phenotype=replace(
            CONFIG.phenotype,
            vision_radius=replace(
                CONFIG.phenotype.vision_radius,
                mutation_probability=0.0,
            ),
            metabolic_rate=replace(
                CONFIG.phenotype.metabolic_rate,
                mutation_probability=0.0,
            ),
            feeding_efficiency=replace(
                CONFIG.phenotype.feeding_efficiency,
                mutation_probability=0.0,
            ),
        ),
    )

    mutated, mutation_events = mutate(
        phenotype,
        random.Random(5),
        config,
    )

    assert mutated == phenotype
    assert mutation_events == 0


def test_mutation_is_bounded_and_counts_clamping_mutations() -> None:
    phenotype = Phenotype(
        vision_radius=8,
        metabolic_rate=1.5,
        feeding_efficiency=1.5,
        sex=Sex.FEMALE,
    )
    config = replace(
        CONFIG,
        phenotype=replace(
            CONFIG.phenotype,
            vision_radius=replace(
                CONFIG.phenotype.vision_radius,
                mutation_probability=1.0,
                mutation_step=3,
            ),
            metabolic_rate=replace(
                CONFIG.phenotype.metabolic_rate,
                mutation_probability=1.0,
                mutation_magnitude=1.0,
            ),
            feeding_efficiency=replace(
                CONFIG.phenotype.feeding_efficiency,
                mutation_probability=1.0,
                mutation_magnitude=1.0,
            ),
        ),
    )

    mutated, mutation_events = mutate(
        phenotype,
        random.Random(123),
        config,
    )

    assert 1 <= mutated.vision_radius <= 8
    assert 0.5 <= mutated.metabolic_rate <= 1.5
    assert 0.5 <= mutated.feeding_efficiency <= 1.5
    assert mutation_events == 3


def test_mutation_applies_independently_and_does_not_mutate_input() -> None:
    phenotype = Phenotype(
        vision_radius=4,
        metabolic_rate=1.0,
        feeding_efficiency=1.0,
        sex=Sex.MALE,
    )
    config = replace(
        CONFIG,
        phenotype=replace(
            CONFIG.phenotype,
            vision_radius=replace(
                CONFIG.phenotype.vision_radius,
                mutation_probability=1.0,
            ),
            metabolic_rate=replace(
                CONFIG.phenotype.metabolic_rate,
                mutation_probability=0.0,
            ),
            feeding_efficiency=replace(
                CONFIG.phenotype.feeding_efficiency,
                mutation_probability=1.0,
                mutation_magnitude=0.05,
            ),
        ),
    )

    mutated, mutation_events = mutate(
        phenotype,
        random.Random(9),
        config,
    )

    assert mutated is not phenotype
    assert mutation_events == 2
    assert phenotype.vision_radius == 4
    assert phenotype.metabolic_rate == 1.0
    assert phenotype.feeding_efficiency == 1.0
