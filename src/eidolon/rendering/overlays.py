from __future__ import annotations

import pygame

from eidolon.rendering.camera import Camera
from eidolon.rendering.theme import Theme


class OverlayRenderer:
    """Draws lightweight analysis overlays without changing simulation state."""

    def __init__(self, theme: Theme) -> None:
        self.theme = theme

    def render_population_density(self, surface: pygame.Surface, simulation, camera: Camera, viewport: pygame.Rect) -> None:
        density: dict[tuple[int, int], int] = {}
        for agent in simulation.agents:
            if not agent.alive:
                continue
            key = (agent.position.x, agent.position.y)
            density[key] = density.get(key, 0) + 1

        for (x, y), count in density.items():
            if count <= 1:
                continue
            sx, sy = camera.world_to_screen(x + 0.5, y + 0.5, viewport)
            radius = max(2, min(16, int(camera.zoom * (1.5 + count))))
            overlay = pygame.Surface((radius * 2 + 4, radius * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(overlay, (*self.theme.info, min(70, 18 + count * 9)), (radius + 2, radius + 2), radius)
            surface.blit(overlay, (sx - radius - 2, sy - radius - 2))

    def draw_world_boundary(self, surface: pygame.Surface, simulation, camera: Camera, viewport: pygame.Rect) -> None:
        top_left = camera.world_to_screen(0, 0, viewport)
        bottom_right = camera.world_to_screen(simulation.world.width, simulation.world.height, viewport)
        rect = pygame.Rect(top_left[0], top_left[1], bottom_right[0] - top_left[0], bottom_right[1] - top_left[1])
        pygame.draw.rect(surface, self.theme.border_strong, rect, 1)
