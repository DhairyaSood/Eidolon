from types import SimpleNamespace

import pygame

from eidolon.config import CONFIG
from eidolon.rendering.agent_renderer import (
    LOW_ENERGY,
    AgentRenderer,
)
from eidolon.rendering.camera import Camera
from eidolon.rendering.theme import THEME
from eidolon.world.position import Position


def test_status_filter_only_draws_enabled_agent_categories() -> None:
    agent = SimpleNamespace(
        id=1,
        alive=True,
        phenotype=SimpleNamespace(sex=SimpleNamespace(value="female")),
        position=Position(0, 0),
        energy=10,
        hunger=0,
    )
    simulation = SimpleNamespace(
        agents=[agent],
        config=CONFIG,
    )
    renderer = AgentRenderer(THEME)
    surface = pygame.Surface((100, 100))
    surface.fill((0, 0, 0))
    options = {
        "agent_statuses": {agent.id: frozenset({LOW_ENERGY})},
        "show_agents": False,
    }

    renderer.render(
        surface,
        simulation,
        Camera(x=0.5, y=0.5, zoom=10),
        pygame.Rect(0, 0, 100, 100),
        selected_id=None,
        highlighted_statuses=frozenset(),
        **options,
    )
    assert surface.get_at((50, 50)) == pygame.Color(0, 0, 0, 255)

    renderer.render(
        surface,
        simulation,
        Camera(x=0.5, y=0.5, zoom=10),
        pygame.Rect(0, 0, 100, 100),
        selected_id=None,
        highlighted_statuses=frozenset({LOW_ENERGY}),
        **options,
    )
    assert surface.get_at((50, 50)) != pygame.Color(0, 0, 0, 255)
