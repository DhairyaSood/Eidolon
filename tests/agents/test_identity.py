import pytest

from eidolon.agents.identity import AgentIdentity


def test_child_identity_records_two_parents_and_generation() -> None:
    identity = AgentIdentity(
        agent_id=3,
        birth_tick=8,
        parent_ids=(1, 2),
        generation=1,
    )

    assert identity.parent_ids == (1, 2)
    assert identity.generation == 1


@pytest.mark.parametrize(
    ("parent_ids", "generation", "match"),
    (
        ((1,), 1, "exactly two parents"),
        ((1, 1), 1, "must be distinct"),
        ((2, 1), 1, "ascending order"),
        ((1, 2), 0, "must have a generation"),
        ((), 1, "founder must have generation zero"),
    ),
)
def test_identity_rejects_invalid_lineage(
    parent_ids: tuple[int, ...],
    generation: int,
    match: str,
) -> None:
    with pytest.raises(ValueError, match=match):
        AgentIdentity(
            agent_id=3,
            parent_ids=parent_ids,
            generation=generation,
        )


def test_identity_rejects_non_integer_generation() -> None:
    with pytest.raises(TypeError, match="generation must be an integer"):
        AgentIdentity(agent_id=1, generation=1.5)
