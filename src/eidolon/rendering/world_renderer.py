from __future__ import annotations

import math

import pygame

from eidolon.rendering.camera import Camera
from eidolon.rendering.theme import Theme
from eidolon.world.biome import Biome
from eidolon.world.position import Position
from eidolon.world.world import World


class WorldRenderer:
    """Asset-free world visualization focused on spatial readability."""

    _BIOME_BASES = {
        Biome.WATER: (29, 61, 79),
        Biome.GRASS: (49, 72, 56),
        Biome.FOREST: (36, 59, 48),
        Biome.DESERT: (86, 73, 48),
        Biome.TUNDRA: (76, 88, 94),
    }

    def __init__(
        self,
        theme: Theme,
    ) -> None:
        self.theme = theme

    def render(
        self,
        surface: pygame.Surface,
        world: World,
        camera: Camera,
        viewport: pygame.Rect,
        mode: str = "NORMAL",
    ) -> None:
        visible = self._visible_bounds(
            world,
            camera,
            viewport,
        )

        pygame.draw.rect(
            surface,
            self.theme.terrain_dark,
            viewport,
        )

        for y in range(
            visible[1],
            visible[3] + 1,
        ):
            for x in range(
                visible[0],
                visible[2] + 1,
            ):
                tile = world.tiles[y][x]

                rect = camera.cell_rect(
                    Position(x, y),
                    viewport,
                )

                if not rect.colliderect(
                    viewport
                ):
                    continue

                rect = rect.clip(
                    viewport
                )

                color = self._tile_color(
                    tile,
                    mode,
                )

                pygame.draw.rect(
                    surface,
                    color,
                    rect,
                )

                if camera.zoom >= 12.0:
                    grid_color = self._grid_color(
                        camera.zoom
                    )

                    pygame.draw.line(
                        surface,
                        grid_color,
                        rect.topright,
                        rect.bottomright,
                        1,
                    )

                    pygame.draw.line(
                        surface,
                        grid_color,
                        rect.bottomleft,
                        rect.bottomright,
                        1,
                    )

                self._draw_tile_detail(
                    surface,
                    rect,
                    tile,
                    mode,
                    camera.zoom,
                )

        self._draw_contours(
            surface,
            world,
            camera,
            viewport,
            visible,
            mode,
        )

        self._draw_frame(
            surface,
            viewport,
        )

    def _tile_color(
        self,
        tile,
        mode: str,
    ) -> tuple[int, int, int]:
        if mode == "ELEVATION":
            value = self._clamp(
                tile.elevation
            )

            return self._lerp(
                (15, 20, 25),
                (115, 125, 132),
                value,
            )

        if mode == "TEMPERATURE":
            value = self._clamp(
                tile.temperature
            )

            return self._gradient(
                (42, 67, 105),
                (137, 70, 52),
                value,
            )

        if mode == "MOISTURE":
            value = self._clamp(
                tile.moisture
            )

            return self._gradient(
                (82, 66, 44),
                (38, 101, 96),
                value,
            )

        if mode == "FOOD":
            ratio = (
                0.0
                if tile.food_capacity <= 0
                else self._clamp(
                    tile.food / tile.food_capacity
                )
            )

            return self._gradient(
                (16, 21, 26),
                self.theme.accent,
                ratio * 0.60,
            )

        base = self._BIOME_BASES.get(
            tile.biome,
            self.theme.terrain_dark,
        )

        elevation_bias = int(
            (
                self._clamp(
                    tile.elevation
                )
                - 0.5
            )
            * 14
        )

        moisture_bias = int(
            (
                self._clamp(
                    tile.moisture
                )
                - 0.5
            )
            * 8
        )

        result = tuple(
            max(
                0,
                min(
                    255,
                    c
                    + elevation_bias
                    + moisture_bias,
                ),
            )
            for c in base
        )

        if (
            tile.flora is None
            and tile.biome
            not in (
                Biome.WATER,
                Biome.TUNDRA,
            )
        ):
            result = tuple(
                max(
                    0,
                    int(c * 0.96),
                )
                for c in result
            )

        return result

    def _draw_tile_detail(
        self,
        surface,
        rect: pygame.Rect,
        tile,
        mode: str,
        zoom: float,
    ) -> None:
        if (
            rect.width < 10
            or rect.height < 10
        ):
            return

        center = rect.center
        size = min(
            rect.width,
            rect.height,
        )

        if mode == "NORMAL":
            if tile.flora is not None:
                stem = max(
                    1,
                    size // 16,
                )

                radius = max(
                    2,
                    min(
                        5,
                        size // 6,
                    ),
                )

                color = (
                    (94, 132, 103)
                    if tile.biome != Biome.TUNDRA
                    else (145, 154, 156)
                )

                pygame.draw.line(
                    surface,
                    color,
                    (
                        center[0],
                        center[1] + radius,
                    ),
                    (
                        center[0],
                        center[1] - radius,
                    ),
                    stem,
                )

                pygame.draw.circle(
                    surface,
                    color,
                    (
                        center[0]
                        - radius // 2,
                        center[1]
                        - radius // 2,
                    ),
                    radius,
                )

                pygame.draw.circle(
                    surface,
                    color,
                    (
                        center[0]
                        + radius // 2,
                        center[1]
                        - radius // 2,
                    ),
                    radius,
                )

            if (
                tile.food_capacity > 0
                and tile.food > 0
            ):
                ratio = self._clamp(
                    tile.food
                    / tile.food_capacity
                )

                arc_rect = rect.inflate(
                    -5,
                    -5,
                )

                pygame.draw.arc(
                    surface,
                    (*self.theme.accent,),
                    arc_rect,
                    0.0,
                    math.tau * ratio,
                    max(
                        1,
                        min(
                            2,
                            size // 12,
                        ),
                    ),
                )

        elif mode == "FOOD":
            if tile.food_capacity > 0:
                ratio = self._clamp(
                    tile.food
                    / tile.food_capacity
                )

                if ratio > 0.04:
                    overlay = pygame.Surface(
                        rect.size,
                        pygame.SRCALPHA,
                    )

                    alpha = int(
                        32
                        + 100 * ratio
                    )

                    radius = max(
                        2,
                        min(
                            size // 4,
                            int(
                                size
                                * (
                                    0.12
                                    + ratio * 0.16
                                )
                            ),
                        ),
                    )

                    pygame.draw.circle(
                        overlay,
                        (
                            *self.theme.accent,
                            alpha,
                        ),
                        (
                            rect.width // 2,
                            rect.height // 2,
                        ),
                        radius,
                    )

                    surface.blit(
                        overlay,
                        rect.topleft,
                    )

        elif (
            mode
            in {
                "ELEVATION",
                "TEMPERATURE",
                "MOISTURE",
            }
            and zoom >= 18.0
        ):
            pygame.draw.circle(
                surface,
                (
                    *self.theme.text_muted,
                ),
                center,
                1,
            )

    def _draw_contours(
        self,
        surface,
        world,
        camera,
        viewport,
        visible,
        mode: str,
    ) -> None:
        if (
            mode not in {
                "NORMAL",
                "ELEVATION",
            }
            or camera.zoom < 18.0
        ):
            return

        for y in range(
            max(
                0,
                visible[1],
            ),
            min(
                world.height - 1,
                visible[3],
            )
            + 1,
        ):
            for x in range(
                max(
                    0,
                    visible[0],
                ),
                min(
                    world.width - 2,
                    visible[2],
                )
                + 1,
            ):
                left = world.tiles[y][x].elevation
                right = world.tiles[y][
                    x + 1
                ].elevation

                level_left = int(
                    left * 6
                )

                level_right = int(
                    right * 6
                )

                if level_left != level_right:
                    continue

                if level_left % 2 != 0:
                    continue

                p1 = camera.world_to_screen(
                    x + 0.20,
                    y + 0.5,
                    viewport,
                )

                p2 = camera.world_to_screen(
                    x + 0.80,
                    y + 0.5,
                    viewport,
                )

                pygame.draw.line(
                    surface,
                    (65, 76, 78),
                    p1,
                    p2,
                    1,
                )

    def _draw_frame(
        self,
        surface: pygame.Surface,
        viewport: pygame.Rect,
    ) -> None:
        pygame.draw.rect(
            surface,
            self.theme.border_strong,
            viewport,
            1,
        )

        inner = viewport.inflate(
            -4,
            -4,
        )

        if (
            inner.width > 0
            and inner.height > 0
        ):
            pygame.draw.rect(
                surface,
                self.theme.border,
                inner,
                1,
            )

    def _grid_color(
        self,
        zoom: float,
    ) -> tuple[int, int, int]:
        if zoom >= 32:
            return (
                39,
                48,
                54,
            )

        return (
            30,
            38,
            44,
        )

    def _visible_bounds(
        self,
        world: World,
        camera: Camera,
        viewport: pygame.Rect,
    ):
        top_left = camera.screen_to_world(
            viewport.left,
            viewport.top,
            viewport,
        )

        bottom_right = camera.screen_to_world(
            viewport.right,
            viewport.bottom,
            viewport,
        )

        left = max(
            0,
            int(
                math.floor(
                    top_left[0]
                )
            )
            - 1,
        )

        top = max(
            0,
            int(
                math.floor(
                    top_left[1]
                )
            )
            - 1,
        )

        right = min(
            world.width - 1,
            int(
                math.ceil(
                    bottom_right[0]
                )
            )
            + 1,
        )

        bottom = min(
            world.height - 1,
            int(
                math.ceil(
                    bottom_right[1]
                )
            )
            + 1,
        )

        return (
            left,
            top,
            right,
            bottom,
        )

    @staticmethod
    def _clamp(
        value: float,
    ) -> float:
        return max(
            0.0,
            min(
                1.0,
                value,
            ),
        )

    @staticmethod
    def _lerp(
        a: tuple[int, int, int],
        b: tuple[int, int, int],
        t: float,
    ) -> tuple[int, int, int]:
        return tuple(
            round(
                x + (y - x) * t
            )
            for x, y in zip(a, b)
        )

    @classmethod
    def _gradient(
        cls,
        a: tuple[int, int, int],
        b: tuple[int, int, int],
        t: float,
    ):
        return cls._lerp(
            a,
            b,
            max(
                0.0,
                min(
                    1.0,
                    t,
                ),
            ),
        )