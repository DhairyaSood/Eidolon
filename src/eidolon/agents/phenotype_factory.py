from __future__ import annotations

import random

from eidolon.agents.phenotype import Phenotype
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
        """Create the initial phenotype for an agent.

        The current default configuration uses fixed phenotype values.
        The RNG is reserved for future stochastic trait distributions.
        """

        if not isinstance(rng, random.Random):
            raise TypeError(
                "rng must be an instance of random.Random."
            )

        phenotype_config = config.phenotype

        return Phenotype(
            vision_radius=phenotype_config.vision_radius,
            metabolic_rate=phenotype_config.metabolic_rate,
            feeding_efficiency=(
                phenotype_config.feeding_efficiency
            ),
        )