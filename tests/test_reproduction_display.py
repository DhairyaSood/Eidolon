from types import SimpleNamespace

from eidolon.rendering.pygame_renderer import _recent_birth_count


def test_recent_birth_count_includes_last_completed_simulation_tick() -> None:
    simulation = SimpleNamespace(
        clock=SimpleNamespace(tick=50),
        agents=[
            SimpleNamespace(alive=True, identity=SimpleNamespace(birth_tick=49)),
            SimpleNamespace(alive=True, identity=SimpleNamespace(birth_tick=50)),
            SimpleNamespace(alive=True, identity=SimpleNamespace(birth_tick=48)),
            SimpleNamespace(alive=False, identity=SimpleNamespace(birth_tick=50)),
        ],
    )

    assert _recent_birth_count(simulation) == 2


def test_recent_birth_count_includes_birth_at_initial_tick() -> None:
    simulation = SimpleNamespace(
        clock=SimpleNamespace(tick=1),
        agents=[
            SimpleNamespace(alive=True, identity=SimpleNamespace(birth_tick=0)),
        ],
    )

    assert _recent_birth_count(simulation) == 1
