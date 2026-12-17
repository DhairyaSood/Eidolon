from __future__ import annotations

import math
from collections.abc import Iterable, Mapping

import pygame

from eidolon.agents.agent import Agent
from eidolon.rendering.agent_renderer import (
    HUNGRY,
    JUVENILE,
    LOW_ENERGY,
    MATE_READY,
)
from eidolon.rendering.camera import Camera
from eidolon.rendering.theme import Fonts, Theme
from eidolon.world.biome import Biome
from eidolon.world.position import Position
from eidolon.world.world import World


class WorldRenderer:
    """Asset-free world visualization focused on spatial readability."""

    _ASCII_GLYPHS = {
        Biome.WATER: "~",
        Biome.GRASS: ".",
        Biome.FOREST: "T",
        Biome.DESERT: ":",
        Biome.TUNDRA: "^",
    }

    _ASCII_COLORS = {
        Biome.WATER: (123, 170, 183),
        Biome.GRASS: (177, 199, 139),
        Biome.FOREST: (139, 173, 135),
        Biome.DESERT: (203, 174, 123),
        Biome.TUNDRA: (174, 188, 184),
    }

    _BIOME_BASES = {
        Biome.WATER: (37, 74, 96),
        Biome.GRASS: (82, 106, 65),
        Biome.FOREST: (40, 77, 58),
        Biome.DESERT: (130, 98, 57),
        Biome.TUNDRA: (94, 111, 125),
    }

    def __init__(
        self,
        theme: Theme,
        fonts: Fonts,
    ) -> None:
        self.theme = theme
        self.fonts = fonts
        self._ascii_glyphs: dict[
            tuple[str, tuple[int, int, int], int],
            pygame.Surface,
        ] = {}

    def render(
        self,
        surface: pygame.Surface,
        world: World,
        camera: Camera,
        viewport: pygame.Rect,
        mode: str = "NORMAL",
        agents: Iterable[Agent] = (),
        selected_agent_id: int | None = None,
        *,
        show_terrain: bool = True,
        show_resources: bool = True,
        agent_statuses: Mapping[int, frozenset[str]] | None = None,
        highlighted_statuses: frozenset[str] = frozenset(),
    ) -> None:
        visible = self._visible_bounds(
            world,
            camera,
            viewport,
        )

        if mode == "ASCII":
            pygame.draw.rect(
                surface,
                self.theme.terrain_dark,
                viewport,
            )
            self._draw_ascii_map(
                surface,
                world,
                camera,
                viewport,
                visible,
                agents,
                selected_agent_id,
                show_terrain,
                show_resources,
                agent_statuses or {},
                highlighted_statuses,
            )
            self._draw_frame(surface, viewport)
            return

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

                tile_mode = (
                    "NORMAL"
                    if mode == "FOOD" and not show_resources
                    else mode
                )
                color = (
                    self._tile_color(tile, tile_mode)
                    if show_terrain or tile_mode == "FOOD"
                    else self.theme.terrain_dark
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

                if show_terrain or show_resources:
                    self._draw_tile_detail(
                        surface,
                        rect,
                        tile,
                        tile_mode,
                        camera.zoom,
                        show_terrain=show_terrain,
                        show_resources=show_resources,
                    )

        if show_terrain:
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

    def _draw_ascii_map(
        self,
        surface: pygame.Surface,
        world: World,
        camera: Camera,
        viewport: pygame.Rect,
        visible: tuple[int, int, int, int],
        agents: Iterable[Agent],
        selected_agent_id: int | None,
        show_terrain: bool,
        show_resources: bool,
        agent_statuses: Mapping[int, frozenset[str]],
        highlighted_statuses: frozenset[str],
    ) -> None:
        font_size = max(
            10,
            min(20, round(camera.zoom * 0.55)),
        )
        sample_step = max(
            1,
            math.ceil(font_size * 1.35 / camera.zoom),
        )
        agents_by_cell: dict[tuple[int, int], list[Agent]] = {}

        for agent in agents:
            if not agent.alive:
                continue
            cell = (
                agent.position.x // sample_step * sample_step,
                agent.position.y // sample_step * sample_step,
            )
            agents_by_cell.setdefault(cell, []).append(agent)

        first_x = max(0, visible[0] // sample_step * sample_step)
        first_y = max(0, visible[1] // sample_step * sample_step)
        font = self.fonts.mono(font_size, bold=True)

        for y in range(first_y, visible[3] + 1, sample_step):
            for x in range(first_x, visible[2] + 1, sample_step):
                if x >= world.width or y >= world.height:
                    continue

                tile = world.tiles[y][x]
                cell_agents = agents_by_cell.get((x, y), [])
                if cell_agents:
                    selected = any(
                        agent.id == selected_agent_id
                        for agent in cell_agents
                    )
                    cell_statuses = set().union(
                        *(
                            agent_statuses.get(agent.id, frozenset())
                            & highlighted_statuses
                            for agent in cell_agents
                        )
                    )
                    if selected:
                        glyph, color = "X", self.theme.text
                    elif LOW_ENERGY in cell_statuses:
                        glyph, color = "!", self.theme.warning
                    elif HUNGRY in cell_statuses:
                        glyph, color = "h", self.theme.warning
                    elif MATE_READY in cell_statuses:
                        glyph, color = "R", self.theme.info
                    elif JUVENILE in cell_statuses:
                        glyph, color = "j", self.theme.accent
                    else:
                        glyph = "&" if len(cell_agents) > 1 else "@"
                        color = self.theme.accent
                elif show_resources and tile.food > 0:
                    glyph, color = "+", self.theme.warning
                elif show_terrain:
                    glyph = (
                        "*"
                        if tile.flora is not None
                        else self._ASCII_GLYPHS.get(
                            tile.biome,
                            " ",
                        )
                    )
                    color = self._ASCII_COLORS.get(
                        tile.biome,
                        self.theme.text_muted,
                    )
                else:
                    glyph, color = " ", self.theme.text_muted

                cache_key = (glyph, color, font_size)
                rendered = self._ascii_glyphs.get(cache_key)
                if rendered is None:
                    rendered = font.render(glyph, True, color)
                    self._ascii_glyphs[cache_key] = rendered

                world_x = min(
                    world.width - 0.5,
                    x + sample_step / 2,
                )
                world_y = min(
                    world.height - 0.5,
                    y + sample_step / 2,
                )
                center = camera.world_to_screen(
                    world_x,
                    world_y,
                    viewport,
                )
                if viewport.collidepoint(center):
                    surface.blit(
                        rendered,
                        rendered.get_rect(center=center),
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
        *,
        show_terrain: bool,
        show_resources: bool,
    ) -> None:
        if (
            show_resources
            and mode != "FOOD"
            and tile.food_capacity > 0
            and tile.food > 0
            and (zoom < 8.0 or mode != "NORMAL")
        ):
            pygame.draw.circle(
                surface,
                self.theme.warning,
                rect.center,
                max(1, min(3, round(zoom * 0.12))),
            )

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
            if show_terrain and tile.flora is not None:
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
                show_resources
                and tile.food_capacity > 0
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

        elif mode == "FOOD" and show_resources:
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
            self.theme.border,
            viewport,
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