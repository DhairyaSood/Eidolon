from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class AgentIdentity:
    """Immutable identity of an Eidolon individual."""

    agent_id: int
    birth_tick: int = 0
    parent_ids: tuple[int, ...] = ()

    def __post_init__(self) -> None:
        if self.agent_id <= 0:
            raise ValueError(
                "agent_id must be greater than zero."
            )

        if self.birth_tick < 0:
            raise ValueError(
                "birth_tick cannot be negative."
            )

        if len(self.parent_ids) > 2:
            raise ValueError(
                "parent_ids cannot contain more than two parents."
            )

        if any(
            parent_id <= 0
            for parent_id in self.parent_ids
        ):
            raise ValueError(
                "parent IDs must be greater than zero."
            )

        if self.agent_id in self.parent_ids:
            raise ValueError(
                "an agent cannot be its own parent."
            )