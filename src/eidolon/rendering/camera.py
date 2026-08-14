from __future__ import annotations

from dataclasses import dataclass
import math

import pygame

from eidolon.world.position import Position
from eidolon.world.world import World


@dataclass
class Camera:
    x: float = 0.0
    y: float = 0.0
    zoom: float = 1.0

    min_zoom: float = 0.60
    max_zoom: float = 64.0

    def fit_world(
        self,
        world: World,
        viewport: pygame.Rect,
        padding: float = 18.0,
    ) -> None:
        """Fit the complete world inside the viewport."""

        usable_width = max(
            1.0,
            viewport.width - padding * 2.0,
        )

        usable_height = max(
            1.0,
            viewport.height - padding * 2.0,
        )

        width_zoom = (
            usable_width / world.width
        )

        height_zoom = (
            usable_height / world.height
        )

        self.zoom = max(
            self.min_zoom,
            min(
                self.max_zoom,
                min(
                    width_zoom,
                    height_zoom,
                ),
            ),
        )

        self.center_on_world(world)

    def center_on_world(
        self,
        world: World,
    ) -> None:
        self.x = world.width / 2.0
        self.y = world.height / 2.0

    def center_on(
        self,
        position: Position | tuple[float, float],
    ) -> None:
        """Center the camera on a world-space position."""

        if isinstance(position, Position):
            self.x = (
                float(position.x) + 0.5
            )
            self.y = (
                float(position.y) + 0.5
            )
        else:
            self.x = float(position[0])
            self.y = float(position[1])

    def focus_on(
        self,
        position: Position | tuple[float, float],
        world: World,
        viewport: pygame.Rect,
        padding: float = 24.0,
    ) -> None:
        """Center on an object and ensure panning is actually possible.

        When the current zoom shows the entire world, clamp_to_world()
        naturally forces the camera back to the world center. This method
        increases the zoom just enough that the selected object can really
        be brought to the center of the screen.
        """

        usable_width = max(
            1.0,
            viewport.width - padding * 2.0,
        )

        usable_height = max(
            1.0,
            viewport.height - padding * 2.0,
        )

        # The larger of these values determines the minimum zoom
        # at which the viewport can no longer see the complete world
        # along at least one axis.
        required_zoom = max(
            usable_width / world.width,
            usable_height / world.height,
        )

        # Give the camera a little breathing room beyond that threshold.
        target_zoom = required_zoom * 1.12

        self.zoom = max(
            self.zoom,
            target_zoom,
        )

        self.zoom = max(
            self.min_zoom,
            min(
                self.max_zoom,
                self.zoom,
            ),
        )

        self.center_on(position)

        self.clamp_to_world(
            world,
            viewport,
        )

        # The first clamp should now be enough to retain the selected
        # position as the visual focus. Recenter once more in case the
        # world is extremely small.
        self.center_on(position)

    def world_to_screen(
        self,
        world_x: float,
        world_y: float,
        viewport: pygame.Rect,
    ) -> tuple[int, int]:
        screen_x = (
            viewport.centerx
            + (
                world_x - self.x
            )
            * self.zoom
        )

        screen_y = (
            viewport.centery
            + (
                world_y - self.y
            )
            * self.zoom
        )

        return (
            round(screen_x),
            round(screen_y),
        )

    def screen_to_world(
        self,
        screen_x: int,
        screen_y: int,
        viewport: pygame.Rect,
    ) -> tuple[float, float]:
        return (
            self.x
            + (
                screen_x
                - viewport.centerx
            )
            / self.zoom,
            self.y
            + (
                screen_y
                - viewport.centery
            )
            / self.zoom,
        )

    def pan_pixels(
        self,
        dx: int,
        dy: int,
    ) -> None:
        self.x -= dx / self.zoom
        self.y -= dy / self.zoom

    def zoom_at(
        self,
        factor: float,
        screen_position: tuple[int, int],
        viewport: pygame.Rect,
    ) -> None:
        before = self.screen_to_world(
            screen_position[0],
            screen_position[1],
            viewport,
        )

        self.zoom = max(
            self.min_zoom,
            min(
                self.max_zoom,
                self.zoom * factor,
            ),
        )

        after = self.screen_to_world(
            screen_position[0],
            screen_position[1],
            viewport,
        )

        self.x += (
            before[0]
            - after[0]
        )

        self.y += (
            before[1]
            - after[1]
        )

    def clamp_to_world(
        self,
        world: World,
        viewport: pygame.Rect,
    ) -> None:
        visible_width = (
            viewport.width
            / self.zoom
        )

        visible_height = (
            viewport.height
            / self.zoom
        )

        half_width = (
            visible_width / 2.0
        )

        half_height = (
            visible_height / 2.0
        )

        if visible_width >= world.width:
            self.x = (
                world.width / 2.0
            )
        else:
            self.x = max(
                half_width,
                min(
                    world.width - half_width,
                    self.x,
                ),
            )

        if visible_height >= world.height:
            self.y = (
                world.height / 2.0
            )
        else:
            self.y = max(
                half_height,
                min(
                    world.height - half_height,
                    self.y,
                ),
            )

    def cell_rect(
        self,
        position: Position,
        viewport: pygame.Rect,
    ) -> pygame.Rect:
        left, top = self.world_to_screen(
            position.x,
            position.y,
            viewport,
        )

        right, bottom = self.world_to_screen(
            position.x + 1.0,
            position.y + 1.0,
            viewport,
        )

        return pygame.Rect(
            left,
            top,
            max(
                1,
                right - left,
            ),
            max(
                1,
                bottom - top,
            ),
        )

    @property
    def world_scale(self) -> float:
        return self.zoom