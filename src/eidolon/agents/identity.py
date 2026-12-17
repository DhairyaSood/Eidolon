from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class AgentIdentity:
    """Immutable identity of an Eidolon individual."""

    agent_id: int
    birth_tick: int = 0
    parent_ids: tuple[int, ...] = ()
    generation: int = 0

    def __post_init__(self) -> None:
        if self.agent_id <= 0:
            raise ValueError(
                "agent_id must be greater than zero."
            )

        if self.birth_tick < 0:
            raise ValueError(
                "birth_tick cannot be negative."
            )

        if (
            isinstance(self.generation, bool)
            or not isinstance(self.generation, int)
        ):
            raise TypeError("generation must be an integer.")

        if len(self.parent_ids) not in (0, 2):
            raise ValueError(
                "parent_ids must contain exactly two parents or be empty."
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

        if len(set(self.parent_ids)) != len(self.parent_ids):
            raise ValueError("parent_ids must be distinct.")

        if self.parent_ids != tuple(sorted(self.parent_ids)):
            raise ValueError("parent_ids must be in ascending order.")

        if self.generation < 0:
            raise ValueError("generation cannot be negative.")

        if self.parent_ids and self.generation == 0:
            raise ValueError(
                "an agent with parents must have a generation."
            )

        if not self.parent_ids and self.generation != 0:
            raise ValueError(
                "a founder must have generation zero."
            )
