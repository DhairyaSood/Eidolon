from __future__ import annotations

import random

from eidolon.agents.phenotype import Phenotype
from eidolon.agents.sex import Sex
from eidolon.config import EidolonConfig


class PhenotypeFactory:
    """Create immutable phenotypes for Eidolon individuals.

    Phenotype creation is intentionally separate from population
    placement and agent construction.

    The RNG is accepted explicitly even though the current default
    phenotype is deterministic. This establishes the correct
    boundary for future configurable trait distributions without
    coupling those distributions to AgentGenerator.
    """

    @staticmethod
    def create_initial(
        config: EidolonConfig,
        rng: random.Random,
    ) -> Phenotype:
        """Create a seeded phenotype within configured initial ranges."""

        if not isinstance(rng, random.Random):
            raise TypeError(
                "rng must be an instance of random.Random."
            )

        phenotype_config = config.phenotype

        return Phenotype(
            vision_radius=rng.randint(
                phenotype_config.vision_radius.initial_minimum,
                phenotype_config.vision_radius.initial_maximum,
            ),
            metabolic_rate=rng.uniform(
                phenotype_config.metabolic_rate.initial_minimum,
                phenotype_config.metabolic_rate.initial_maximum,
            ),
            feeding_efficiency=rng.uniform(
                phenotype_config.feeding_efficiency.initial_minimum,
                phenotype_config.feeding_efficiency.initial_maximum,
            ),
            sex=(
                Sex.FEMALE
                if rng.random() < phenotype_config.female_birth_probability
                else Sex.MALE
            ),
        )
