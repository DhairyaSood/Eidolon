from __future__ import annotations

import random
from typing import Any

from eidolon.agents.phenotype import Phenotype
from eidolon.agents.sex import Sex


def stochastic_round(value: float, rng: random.Random) -> int:
    """Round a fractional mean upward with probability equal to its fraction."""
    if not isinstance(rng, random.Random):
        raise TypeError("rng must be a random.Random.")

    lower = int(value)
    fraction = value - lower
    if fraction <= 0.0:
        return lower
    if fraction >= 1.0:
        return lower + 1
    return lower + (1 if rng.random() < fraction else 0)


def _phenotype_config(config: Any) -> Any:
    if hasattr(config, "phenotype"):
        return config.phenotype
    return config


def combine(
    parent_a: Phenotype,
    parent_b: Phenotype,
    rng: random.Random,
    config: Any,
) -> Phenotype:
    """Return midpoint inherited trait values without mutation or parent state."""
    if not isinstance(parent_a, Phenotype) or not isinstance(parent_b, Phenotype):
        raise TypeError("parent_a and parent_b must be Phenotype instances.")

    phenotype_config = _phenotype_config(config)
    vision_radius = stochastic_round(
        (
            parent_a.vision_radius
            + parent_b.vision_radius
        )
        / 2.0,
        rng,
    )

    # Sex is assigned independently at birth; use FEMALE as a neutral placeholder
    # for the pre-mutation phenotype value object.
    return Phenotype(
        vision_radius=vision_radius,
        metabolic_rate=(
            parent_a.metabolic_rate
            + parent_b.metabolic_rate
        )
        / 2.0,
        feeding_efficiency=(
            parent_a.feeding_efficiency
            + parent_b.feeding_efficiency
        )
        / 2.0,
        sex=Sex.FEMALE,
    )
