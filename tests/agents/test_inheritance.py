from __future__ import annotations

import random

from eidolon.agents.inheritance import combine, stochastic_round
from eidolon.agents.phenotype import Phenotype
from eidolon.agents.sex import Sex
from eidolon.config import CONFIG


def test_stochastic_round_is_unbiased_for_equal_fraction_values() -> None:
    values = [
        stochastic_round(2.25, random.Random(seed))
        for seed in range(100)
    ]

    assert set(values) == {2, 3}
    assert abs(sum(values) / len(values) - 2.25) < 0.15


def test_stochastic_round_always_uses_lower_for_whole_values() -> None:
    assert stochastic_round(3.0, random.Random(1)) == 3


def test_combine_returns_midpoint_trait_values() -> None:
    parent_a = Phenotype(
        vision_radius=2,
        metabolic_rate=0.8,
        feeding_efficiency=1.2,
        sex=Sex.FEMALE,
    )
    parent_b = Phenotype(
        vision_radius=3,
        metabolic_rate=1.2,
        feeding_efficiency=0.8,
        sex=Sex.MALE,
    )

    inherited = combine(
        parent_a,
        parent_b,
        random.Random(1234),
        CONFIG,
    )

    assert inherited.vision_radius == 2 or inherited.vision_radius == 3
    assert inherited.metabolic_rate == 1.0
    assert inherited.feeding_efficiency == 1.0


def test_combine_is_deterministic_and_does_not_mutate_parents() -> None:
    parent_a = Phenotype(
        vision_radius=1,
        metabolic_rate=0.9,
        feeding_efficiency=1.1,
    )
    parent_b = Phenotype(
        vision_radius=4,
        metabolic_rate=1.1,
        feeding_efficiency=0.9,
    )

    first = combine(parent_a, parent_b, random.Random(77), CONFIG)
    second = combine(parent_a, parent_b, random.Random(77), CONFIG)

    assert first == second
    assert parent_a.vision_radius == 1
    assert parent_b.vision_radius == 4
