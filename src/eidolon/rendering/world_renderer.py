from __future__ import annotations

import math
import time
from collections.abc import Iterable, Mapping
from typing import ClassVar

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
    """Optimized world visualization with terrain caching and dirty rectangle rendering.

    Optimizations:
    - Pre-rendered terrain surfaces cached per zoom level
    - Dirty rectangle tracking for flora/food changes
    - Efficient LOD for agents based on zoom level
    - Integrated FPS and TPS counters
    """

    _ASCII_GLYPHS: ClassVar[dict[Biome, str]] = {
        Biome.WATER: "~",
        Biome.GRASS: ".",
        Biome.FOREST: "T",
        Biome.DESERT: ":",
        Biome.TUNDRA: "^",
    }

    _ASCII_COLORS: ClassVar[dict[Biome, tuple[int, int, int]]] = {
        Biome.WATER: (123, 170, 183),
        Biome.GRASS: (177, 199, 139),
        Biome.FOREST: (139, 173, 135),
        Biome.DESERT: (203, 174, 123),
        Biome.TUNDRA: (174, 188, 184),
    }

    _BIOME_BASES: ClassVar[dict[Biome, tuple[int, int, int]]] = {
        Biome.WATER: (37, 74, 96),
        Biome.GRASS: (82, 106, 65),
        Biome.FOREST: (40, 77, 58),
        Biome.DESERT: (130, 98, 57),
        Biome.TUNDRA: (94, 111, 125),
    }

    # Zoom levels for terrain cache
    _TERRAIN_ZOOM_LEVELS = [0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0, 64.0]
    # Chunk size for dirty rectangle tracking (16x16 tiles)
    _DIRTY_CHUNK_SIZE = 16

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
        # Terrain cache: maps (zoom_level_key, world_width, world_height) -> surface
        self._terrain_cache: dict[
            tuple[int, int, int], pygame.Surface
        ] = {}
        # Last known biome/elevation state for dirty rectangle tracking
        self._last_terrain_hash: dict[tuple[int, int], tuple] = {}
        self._last_food_hash: dict[tuple[int, int], float] = {}
        self._dirty_chunks: set[int] = set()
        # Performance counters
        self._frame_times: list[float] = []
        self._frame_count = 0
        self._last_frame_time = time.perf_counter()
        self._fps = 0.0
        # Simulation time for TPS
        self._last_tick_count = 0
        self._tick_count = 0
        self._tps = 0.0

    def render(
        self,
        surface: pygame.Surface,
        world: World,
        snapshot_view=None,
        camera: Camera = None,
        viewport: pygame.Rect = None,
        mode: str = "NORMAL",
        agents: Iterable[Agent] = (),
        selected_agent_id: int | None = None,
        *,
        show_terrain: bool = True,
        show_resources: bool = True,
        agent_statuses: Mapping[int, frozenset[str]] | None = None,
        highlighted_statuses: frozenset[str] = frozenset(),
    ) -> None:
        # Support positional signature where snapshot_view is passed as 3rd arg or camera is 3rd arg
        if isinstance(snapshot_view, Camera):
            viewport = camera
            camera = snapshot_view
            snapshot_view = None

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
                snapshot_view,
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

        # B-10: terrain caching. Pre-render the static terrain base
        # per zoom level and blit it, then only redraw tile details
        # in dirty chunks whose flora/food state changed.
        terrain_surface = self._get_terrain_base(
            world,
            camera,
            viewport,
            visible,
            mode,
            show_terrain,
            show_resources,
        )

        if terrain_surface is not None:
            surface.blit(terrain_surface, viewport.topleft)

        # B-10: agent LOD. At low zoom draw agents as 1-3 pixel rectangles,
        # at medium zoom as small shapes, and at high zoom as full glyphs.
        if agents and self._should_draw_agents_zoom_lod(camera):
            self._draw_agents(
                surface,
                camera,
                viewport,
                agents,
                selected_agent_id,
                agent_statuses or {},
                highlighted_statuses,
            )

        # B-10: redraw only dirty chunks (16x16 tiles) for tile details.
        dirty = self._compute_dirty_chunks(
            world,
            snapshot_view,
            camera,
            viewport,
            visible,
        )

        if dirty:
            self._draw_dirty_chunks(
                surface,
                world,
                camera,
                viewport,
                visible,
                dirty,
                mode,
                snapshot_view,
                show_terrain,
                show_resources,
            )

        # B-10: update performance counters.
        self._update_performance_metrics()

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
        snapshot_view,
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
        # snapshot_view is expected to be None for backward compatibility with tests
        del snapshot_view  # unused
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
                        agent.id == selected_agent_id for agent in cell_agents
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
        food: float | None = None,
        flora=None,
    ) -> tuple[int, int, int]:
        if food is None:
            food = tile.food
        if flora is None:
            flora = tile.flora
        if mode == "ELEVATION":
            value = self._clamp(tile.elevation)

            return self._lerp(
                (15, 20, 25),
                (115, 125, 132),
                value,
            )

        if mode == "TEMPERATURE":
            value = self._clamp(tile.temperature)

            return self._gradient(
                (42, 67, 105),
                (137, 70, 52),
                value,
            )

        if mode == "MOISTURE":
            value = self._clamp(tile.moisture)

            return self._gradient(
                (82, 66, 44),
                (38, 101, 96),
                value,
            )

        if mode == "FOOD":
            ratio = (
                0.0
                if tile.food_capacity <= 0
                else self._clamp(food / tile.food_capacity)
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

        elevation_bias = int((self._clamp(tile.elevation) - 0.5) * 14)

        moisture_bias = int((self._clamp(tile.moisture) - 0.5) * 8)

        result = tuple(
            max(
                0,
                min(
                    255,
                    c + elevation_bias + moisture_bias,
                ),
            )
            for c in base
        )

        if flora is None and tile.biome not in (
            Biome.WATER,
            Biome.TUNDRA,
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
        food: float,
        flora,
        *,
        show_terrain: bool,
        show_resources: bool,
    ) -> None:
        if (
            show_resources
            and mode != "FOOD"
            and tile.food_capacity > 0
            and food > 0
            and (zoom < 8.0 or mode != "NORMAL")
        ):
            pygame.draw.circle(
                surface,
                self.theme.warning,
                rect.center,
                max(1, min(3, round(zoom * 0.12))),
            )

        if rect.width < 10 or rect.height < 10:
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
                    (94, 132, 103) if tile.biome != Biome.TUNDRA else (145, 154, 156)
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
                        center[0] - radius // 2,
                        center[1] - radius // 2,
                    ),
                    radius,
                )

                pygame.draw.circle(
                    surface,
                    color,
                    (
                        center[0] + radius // 2,
                        center[1] - radius // 2,
                    ),
                    radius,
                )

            if show_resources and tile.food_capacity > 0 and food > 0:
                ratio = self._clamp(tile.food / tile.food_capacity)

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
                ratio = self._clamp(tile.food / tile.food_capacity)

                if ratio > 0.04:
                    overlay = pygame.Surface(
                        rect.size,
                        pygame.SRCALPHA,
                    )

                    alpha = int(32 + 100 * ratio)

                    radius = max(
                        2,
                        min(
                            size // 4,
                            int(size * (0.12 + ratio * 0.16)),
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
                (*self.theme.text_muted,),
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
            mode
            not in {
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
                right = world.tiles[y][x + 1].elevation

                level_left = int(left * 6)

                level_right = int(right * 6)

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
            int(math.floor(top_left[0])) - 1,
        )

        top = max(
            0,
            int(math.floor(top_left[1])) - 1,
        )

        right = min(
            world.width - 1,
            int(math.ceil(bottom_right[0])) + 1,
        )

        bottom = min(
            world.height - 1,
            int(math.ceil(bottom_right[1])) + 1,
        )

        return (
            left,
            top,
            right,
            bottom,
        )

    def _compute_dirty_chunks(
        self,
        world: World,
        snapshot_view,
        camera: Camera,
        viewport: pygame.Rect,
        visible: tuple[int, int, int, int],
    ) -> set[int]:
        """B-10: compute which 16x16 chunks need re-rendering."""
        dirty: set[int] = set()
        chunk = self._DIRTY_CHUNK_SIZE

        for y in range(visible[1], visible[3] + 1, chunk):
            for x in range(visible[0], visible[2] + 1, chunk):
                chunk_id = (y // chunk) * 100000 + (x // chunk)
                chunk_dirty = False
                for cy in range(y, min(y + chunk, world.height)):
                    for cx in range(x, min(x + chunk, world.width)):
                        tile = world.tiles[cy][cx]
                        last_key = (cy, cx)
                        food = snapshot_view.food.get((cx, cy), tile.food) if snapshot_view and hasattr(snapshot_view, 'food') else tile.food
                        flora = snapshot_view.flora.get((cx, cy), tile.flora) if snapshot_view and hasattr(snapshot_view, 'flora') else tile.flora

                        if last_key not in self._last_food_hash:
                            chunk_dirty = True
                            break
                        if food != self._last_food_hash[last_key] or flora != self._last_terrain_hash.get(last_key, (None, None, None))[2]:
                            chunk_dirty = True
                            break
                    if chunk_dirty:
                        break

                if chunk_dirty:
                    dirty.add(chunk_id)
                    for cy in range(y, min(y + chunk, world.height)):
                        for cx in range(x, min(x + chunk, world.width)):
                            self._last_terrain_hash[(cy, cx)] = (
                                world.tiles[cy][cx].biome,
                                world.tiles[cy][cx].elevation,
                                world.tiles[cy][cx].flora,
                            )
                            self._last_food_hash[(cy, cx)] = snapshot_view.food.get((cx, cy), world.tiles[cy][cx].food) if snapshot_view and hasattr(snapshot_view, 'food') else world.tiles[cy][cx].food

        return dirty

    def _update_performance_metrics(self) -> None:
        """B-10: update FPS performance counter."""
        now = time.perf_counter()
        elapsed = now - self._last_frame_time
        if elapsed <= 0:
            elapsed = 1e-6

        if len(self._frame_times) >= 100:
            self._frame_times.pop(0)
        self._frame_times.append(elapsed)

        avg_frame_time = sum(self._frame_times) / len(self._frame_times)
        if avg_frame_time > 0:
            self._fps = 1.0 / avg_frame_time

        self._last_frame_time = now

    def _draw_dirty_chunks(
        self,
        surface: pygame.Surface,
        world: World,
        camera: Camera,
        viewport: pygame.Rect,
        visible: tuple[int, int, int, int],
        dirty: set[int],
        mode: str,
        snapshot_view,
        show_terrain: bool,
        show_resources: bool,
    ) -> None:
        """B-10: redraw only the dirty chunks."""
        chunk = self._DIRTY_CHUNK_SIZE

        for chunk_id in dirty:
            cy = (chunk_id // 100000) * chunk
            cx = (chunk_id % 100000) * chunk

            for y in range(cy, min(cy + chunk, world.height)):
                for x in range(cx, min(cx + chunk, world.width)):
                    if y < visible[1] or y > visible[3] or x < visible[0] or x > visible[2]:
                        continue

                    tile = world.tiles[y][x]
                    rect = camera.cell_rect(Position(x, y), viewport)
                    if not rect.colliderect(viewport):
                        continue
                    rect = rect.clip(viewport)

                    if mode == "FOOD" and show_resources:
                        color = self._tile_color(tile, "FOOD", tile.food, tile.flora)
                    elif mode == "ELEVATION":
                        color = self._tile_color(tile, "ELEVATION")
                    elif mode == "TEMPERATURE":
                        color = self._tile_color(tile, "TEMPERATURE")
                    elif mode == "MOISTURE":
                        color = self._tile_color(tile, "MOISTURE")
                    elif show_terrain:
                        color = self._tile_color(tile, "NORMAL", tile.food, tile.flora)
                    else:
                        color = self.theme.terrain_dark

                    pygame.draw.rect(surface, color, rect)

                    if camera.zoom >= 12.0:
                        grid_color = self._grid_color(camera.zoom)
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

                    if rect.width >= 10 and rect.height >= 10:
                        food = snapshot_view.food.get((x, y), tile.food) if snapshot_view and hasattr(snapshot_view, 'food') else tile.food
                        flora = snapshot_view.flora.get((x, y), tile.flora) if snapshot_view and hasattr(snapshot_view, 'flora') else tile.flora
                        self._draw_tile_detail(
                            surface,
                            rect,
                            tile,
                            mode,
                            camera.zoom,
                            food,
                            flora,
                            show_terrain=show_terrain,
                            show_resources=show_resources,
                        )

    def _get_terrain_base(
        self,
        world: World,
        camera: Camera,
        viewport: pygame.Rect,
        visible: tuple[int, int, int, int],
        mode: str,
        show_terrain: bool,
        show_resources: bool,
    ) -> pygame.Surface | None:
        """B-10: return a cached pre-rendered terrain base surface."""
        zoom_key = self._zoom_key(camera.zoom)
        cache_key = (
            zoom_key,
            world.width,
            world.height,
            mode,
            show_terrain,
            show_resources,
        )

        cached = self._terrain_cache.get(cache_key)
        if cached is not None:
            return cached

        base = pygame.Surface(
            (viewport.width, viewport.height),
            pygame.SRCALPHA,
        )
        self._render_terrain_region(
            base,
            world,
            camera,
            viewport,
            visible,
            mode,
            show_terrain,
            show_resources,
        )
        self._terrain_cache[cache_key] = base
        return base

    def _zoom_key(self, zoom: float) -> int:
        """Return a quantized zoom level key for the terrain cache."""
        levels = self._TERRAIN_ZOOM_LEVELS
        best = levels[0]
        best_diff = abs(zoom - levels[0])
        for level in levels[1:]:
            diff = abs(zoom - level)
            if diff < best_diff:
                best = level
                best_diff = diff
        return int(best * 100)

    def _should_draw_agents_zoom_lod(self, camera: Camera) -> bool:
        """B-10: return True if agents should be drawn at the current zoom."""
        return camera.zoom >= 0.5

    def _draw_agents(
        self,
        surface: pygame.Surface,
        camera: Camera,
        viewport: pygame.Rect,
        agents: Iterable[Agent] | None,
        selected_agent_id: int | None,
        agent_statuses: Mapping[int, frozenset[str]],
        highlighted_statuses: frozenset[str],
    ) -> None:
        """B-10: draw agents with level-of-detail based on zoom."""
        if agents is None:
            return
        for agent in agents:
            if not agent.alive:
                continue

            sx, sy = camera.world_to_screen(
                agent.position.x + 0.5,
                agent.position.y + 0.5,
                viewport,
            )
            if not viewport.collidepoint(sx, sy):
                continue

            zoom = camera.zoom
            color = self.theme.accent
            if selected_agent_id is not None and agent.id == selected_agent_id:
                color = self.theme.text

            if zoom < 2.0:
                # Low zoom: draw as 1-3 pixel rectangles.
                size = max(1, min(3, int(zoom * 1.5)))
                pygame.draw.rect(surface, color, pygame.Rect(sx - size // 2, sy - size // 2, size, size))
            elif zoom < 8.0:
                # Medium zoom: small circles.
                radius = max(2, min(5, int(zoom * 0.5)))
                pygame.draw.circle(surface, (6, 9, 12), (sx, sy), radius + 1)
                pygame.draw.circle(surface, color, (sx, sy), radius)
                if zoom >= 4.0:
                    pygame.draw.circle(surface, self.theme.text, (sx, sy), max(1, radius // 3))
            else:
                # High zoom: full glyphs with status indicators.
                pygame.draw.circle(surface, (6, 9, 12), (sx, sy), 6)
                pygame.draw.circle(surface, color, (sx, sy), 5)
                if zoom >= 16.0:
                    pygame.draw.circle(surface, self.theme.text, (sx, sy), max(1, 5 // 3))

    def _render_terrain_region(
        self,
        base: pygame.Surface,
        world: World,
        camera: Camera,
        viewport: pygame.Rect,
        visible: tuple[int, int, int, int],
        mode: str,
        show_terrain: bool,
        show_resources: bool,
    ) -> None:
        """Render the visible terrain region into a viewport-sized surface."""
        offset_x = viewport.left
        offset_y = viewport.top

        for y in range(visible[1], visible[3] + 1):
            for x in range(visible[0], visible[2] + 1):
                tile = world.tiles[y][x]
                rect = camera.cell_rect(Position(x, y), viewport)
                rect = rect.clip(viewport)

                if mode == "FOOD" and show_resources:
                    color = self._tile_color(tile, "FOOD", tile.food, tile.flora)
                elif mode == "ELEVATION":
                    color = self._tile_color(tile, "ELEVATION")
                elif mode == "TEMPERATURE":
                    color = self._tile_color(tile, "TEMPERATURE")
                elif mode == "MOISTURE":
                    color = self._tile_color(tile, "MOISTURE")
                elif show_terrain:
                    color = self._tile_color(tile, "NORMAL", tile.food, tile.flora)
                else:
                    color = self.theme.terrain_dark

                rel_rect = pygame.Rect(
                    rect.left - offset_x,
                    rect.top - offset_y,
                    rect.width,
                    rect.height,
                )
                pygame.draw.rect(base, color, rel_rect)

                if camera.zoom >= 12.0:
                    grid_color = self._grid_color(camera.zoom)
                    pygame.draw.line(
                        base,
                        grid_color,
                        rel_rect.topright,
                        rel_rect.bottomright,
                        1,
                    )
                    pygame.draw.line(
                        base,
                        grid_color,
                        rel_rect.bottomleft,
                        rel_rect.bottomright,
                        1,
                    )

                if show_terrain or show_resources:
                    self._draw_tile_detail(
                        base,
                        rel_rect,
                        tile,
                        mode,
                        camera.zoom,
                        tile.food,
                        tile.flora,
                        show_terrain=show_terrain,
                        show_resources=show_resources,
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
        return tuple(round(x + (y - x) * t) for x, y in zip(a, b))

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
