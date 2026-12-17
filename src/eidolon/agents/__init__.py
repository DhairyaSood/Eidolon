"""Agent-domain models and systems for Eidolon."""

from eidolon.agents.agent import Agent
from eidolon.agents.agent_factory import AgentFactory
from eidolon.agents.identity import AgentIdentity
from eidolon.agents.phenotype import Phenotype
from eidolon.agents.phenotype_factory import PhenotypeFactory
from eidolon.agents.sex import Sex
from eidolon.agents.inheritance import combine
from eidolon.agents.mutation import mutate
from eidolon.agents.reproduction import (
    ReproductionResult,
    ReproductionSystem,
    discover_adjacent_pairs,
    is_reproduction_eligible,
)
from eidolon.agents.physiology import (
    PhysiologicalEffects,
    Physiology,
)

__all__ = [
    "Agent",
    "AgentFactory",
    "AgentIdentity",
    "Phenotype",
    "PhenotypeFactory",
    "Sex",
    "combine",
    "mutate",
    "ReproductionResult",
    "ReproductionSystem",
    "discover_adjacent_pairs",
    "is_reproduction_eligible",
    "PhysiologicalEffects",
    "Physiology",
]
