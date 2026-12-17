from __future__ import annotations

import math
from collections.abc import Mapping

import pygame

from eidolon.agents.reproduction import is_reproduction_eligible
from eidolon.rendering.camera import Camera
from eidolon.rendering.theme import Theme


LOW_ENERGY = "low_energy"
HUNGRY = "hungry"
MATE_READY = "mate_ready"
JUVENILE = "juvenile"


def classify_agent_statuses(simulation) -> dict[int, frozenset[str]]:
    config = simulation.config
    statuses: dict[int, frozenset[str]] = {}
    for agent in simulation.agents:
        if not agent.alive:
            continue

        agent_statuses = set()
        if agent.energy <= config.needs.maximum_energy * 0.25:
            agent_statuses.add(LOW_ENERGY)
        if agent.hunger >= config.needs.maximum_hunger * 0.75:
            agent_statuses.add(HUNGRY)
        if is_reproduction_eligible(
            agent,
            tick=simulation.clock.tick,
            config=config,
        ):
            agent_statuses.add(MATE_READY)
        if (
            agent.age is not None
            and agent.age < config.reproduction.maturity_age
        ):
            agent_statuses.add(JUVENILE)
        statuses[agent.id] = frozenset(agent_statuses)
    return statuses


class AgentRenderer:
    """Renders agents as technical visualization glyphs rather than sprites."""

    def __init__(self, theme: Theme) -> None:
        self.theme = theme

    def render(
        self,
        surface: pygame.Surface,
        simulation,
        camera: Camera,
        viewport: pygame.Rect,
        selected_id: int | None,
        *,
        agent_statuses: Mapping[int, frozenset[str]] | None = None,
        show_agents: bool = True,
        highlighted_statuses: frozenset[str] = frozenset(),
    ) -> None:
        agent_statuses = agent_statuses or {}
        status_colors = {
            LOW_ENERGY: self.theme.danger,
            HUNGRY: self.theme.warning,
            MATE_READY: self.theme.info,
            JUVENILE: self.theme.accent,
        }
        for agent in simulation.agents:
            if not agent.alive:
                continue
            statuses = agent_statuses.get(agent.id, frozenset())
            visible_statuses = statuses & highlighted_statuses
            if not show_agents and not visible_statuses:
                continue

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
            color = (
                self.theme.accent
                if sex == "female"
                else self.theme.info
            )
            for index, status in enumerate(
                (LOW_ENERGY, HUNGRY, MATE_READY, JUVENILE)
            ):
                if status in visible_statuses:
                    pygame.draw.circle(
                        surface,
                        status_colors[status],
                        (sx, sy),
                        radius + 3 + index * 3,
                        1,
                    )

            if is_selected:
                self._draw_selection_ring(surface, (sx, sy), radius)
                self._draw_vision(surface, agent, camera, viewport)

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
