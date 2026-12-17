from __future__ import annotations

import math
import pygame

from eidolon.rendering.camera import Camera
from eidolon.rendering.theme import Theme


class AgentRenderer:
    """Renders agents as technical visualization glyphs rather than sprites."""

    def __init__(self, theme: Theme) -> None:
        self.theme = theme

    def render(self, surface: pygame.Surface, simulation, camera: Camera, viewport: pygame.Rect, selected_id: int | None) -> None:
        agents = [agent for agent in simulation.agents if agent.alive]
        for agent in agents:
            sx, sy = camera.world_to_screen(agent.position.x + 0.5, agent.position.y + 0.5, viewport)
            if not viewport.inflate(20, 20).collidepoint(sx, sy):
                continue
            radius = max(2, min(7, int(2.2 + camera.zoom * 0.25)))
            is_selected = agent.id == selected_id
            sex = (
                agent.phenotype.sex.value
                if agent.phenotype is not None
                else "female"
            )
            age = agent.age if agent.age is not None else 0
            if age <= 20:
                newborn_radius = radius + 4 + min(5, age)
                pygame.draw.circle(
                    surface,
                    self.theme.accent,
                    (sx, sy),
                    newborn_radius,
                    1,
                )
            if is_selected:
                self._draw_selection_ring(surface, (sx, sy), radius)
                self._draw_vision(surface, agent, camera, viewport)
            energy_ratio = max(0.0, min(1.0, agent.energy / 100.0))
            hunger_ratio = max(0.0, min(1.0, agent.hunger / 100.0))
            color = (
                self.theme.accent
                if sex == "female"
                else self.theme.info
            )
            if energy_ratio <= 0.25 or hunger_ratio >= 0.75:
                color = self._agent_color(energy_ratio, hunger_ratio)
            pygame.draw.circle(surface, (6, 9, 12), (sx, sy), radius + 2)
            pygame.draw.circle(surface, color, (sx, sy), radius)
            if camera.zoom >= 3.0:
                pygame.draw.circle(surface, self.theme.text, (sx, sy), max(1, radius // 3))

    def _draw_selection_ring(self, surface: pygame.Surface, center: tuple[int, int], radius: int) -> None:
        pygame.draw.circle(surface, self.theme.accent, center, radius + 7, 1)
        pygame.draw.circle(surface, (*self.theme.accent, 80), center, radius + 11, 1)

    def _draw_vision(self, surface: pygame.Surface, agent, camera: Camera, viewport: pygame.Rect) -> None:
        radius = max(1, agent.vision_radius) * camera.zoom
        if radius < 3:
            return
        overlay = pygame.Surface((viewport.width, viewport.height), pygame.SRCALPHA)
        cx, cy = camera.world_to_screen(agent.position.x + 0.5, agent.position.y + 0.5, viewport)
        pygame.draw.circle(overlay, (*self.theme.info, 18), (cx - viewport.left, cy - viewport.top), int(radius))
        pygame.draw.circle(overlay, (*self.theme.info, 110), (cx - viewport.left, cy - viewport.top), int(radius), 1)
        surface.blit(overlay, viewport.topleft)

    def _agent_color(self, energy: float, hunger: float) -> tuple[int, int, int]:
        if hunger >= 0.75:
            return self.theme.warning
        if energy <= 0.25:
            return self.theme.danger
        # Interpolate from cool information blue to neutral green as health rises.
        return tuple(round(self.theme.info[i] * (1.0 - energy) + self.theme.accent[i] * energy) for i in range(3))

    @staticmethod
    def nearest_agent(simulation, world_x: float, world_y: float, max_distance: float = 0.75):
        best = None
        best_distance = max_distance
        for agent in simulation.agents:
            if not agent.alive:
                continue
            dx = (agent.position.x + 0.5) - world_x
            dy = (agent.position.y + 0.5) - world_y
            distance = math.hypot(dx, dy)
            if distance < best_distance:
                best = agent
                best_distance = distance
        return best
