from __future__ import annotations

import random
from typing import Any

from eidolon.agents.phenotype import Phenotype


def _phenotype_config(config: Any) -> Any:
    if hasattr(config, "phenotype"):
        return config.phenotype
    return config


def mutate(
    inherited: Phenotype,
    rng: random.Random,
    config: Any,
) -> tuple[Phenotype, int]:
    """Apply bounded independent mutations and return phenotype plus event count."""
    if not isinstance(inherited, Phenotype):
        raise TypeError("inherited must be a Phenotype.")
    if not isinstance(rng, random.Random):
        raise TypeError("rng must be a random.Random.")

    phenotype_config = _phenotype_config(config)
    mutation_events = 0

    vision_config = phenotype_config.vision_radius
    vision_radius = inherited.vision_radius
    if rng.random() < vision_config.mutation_probability:
        mutation_events += 1
        vision_radius += (
            vision_config.mutation_step
            if rng.random() < 0.5
            else -vision_config.mutation_step
        )
    vision_radius = max(
        vision_config.minimum,
        min(vision_config.maximum, vision_radius),
    )

    metabolic_config = phenotype_config.metabolic_rate
    metabolic_rate = inherited.metabolic_rate
    if rng.random() < metabolic_config.mutation_probability:
        mutation_events += 1
        metabolic_rate += rng.uniform(
            -metabolic_config.mutation_magnitude,
            metabolic_config.mutation_magnitude,
        )
    metabolic_rate = max(
        metabolic_config.minimum,
        min(metabolic_config.maximum, metabolic_rate),
    )

    feeding_config = phenotype_config.feeding_efficiency
    feeding_efficiency = inherited.feeding_efficiency
    if rng.random() < feeding_config.mutation_probability:
        mutation_events += 1
        feeding_efficiency += rng.uniform(
            -feeding_config.mutation_magnitude,
            feeding_config.mutation_magnitude,
        )
    feeding_efficiency = max(
        feeding_config.minimum,
        min(feeding_config.maximum, feeding_efficiency),
    )

    return (
        Phenotype(
            vision_radius=vision_radius,
            metabolic_rate=metabolic_rate,
            feeding_efficiency=feeding_efficiency,
            sex=inherited.sex,
        ),
        mutation_events,
    )
