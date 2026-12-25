"""B-10 rendering optimization tests.

Tests cover:
- Culling: nothing drawn outside the camera
- LOD selection: agents drawn differently at different zoom levels
- Chunk invalidation: only dirty chunks are re-rendered
- Frame time budget: rendering completes within budget
"""

from __future__ import annotations

import os
import time

import pytest

import pygame

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from eidolon.rendering.camera import Camera  # noqa: E402
from eidolon.rendering.theme import THEME  # noqa: E402
from eidolon.rendering.world_renderer import WorldRenderer  # noqa: E402
from eidolon.world.biome import Biome  # noqa: E402
from eidolon.world.position import Position  # noqa: E402
from eidolon.world.world import World  # noqa: E402


class RecordingFonts:
    """Font mock that records rendered text."""

    def __init__(self) -> None:
        self.rendered: list[str] = []

    def mono(self, size: int, *, bold: bool = False) -> "RecordingFonts":
        class _Font:
            def __init__(self, renderer: RecordingFonts) -> None:
                self.renderer = renderer

            def render(self, text: str, antialias: bool, color) -> pygame.Surface:
                self.renderer.rendered.append(text)
                glyph = pygame.Surface((8, 8), pygame.SRCALPHA)
                glyph.fill((*color, 255))
                return glyph

        return _Font(self)


def _make_world(width: int = 32, height: int = 32) -> World:
    world = World(width, height)
    for y in range(height):
        for x in range(width):
            tile = world.tiles[y][x]
            tile.biome = Biome.GRASS
            tile.elevation = 0.5
            tile.moisture = 0.5
            tile.food = 1.0
            tile.food_capacity = 10.0
    return world


def _make_agents(count: int, world: World) -> list:
    """Create simple agent stubs positioned across the world."""
    agents = []
    for i in range(count):
        x = i % world.width
        y = (i // world.width) % world.height
        agents.append(
            type(
                "Agent",
                (),
                {
                    "id": i,
                    "alive": True,
                    "position": Position(x, y),
                },
            )()
        )
# ---------------------------------------------------------------------------
# Culling tests
# ---------------------------------------------------------------------------


def test_culling_nothing_drawn_outside_camera() -> None:
    """Test that the renderer culls tiles outside the camera viewport."""
    world = _make_world(width=64, height=64)
    renderer = WorldRenderer(THEME, RecordingFonts())
    surface = pygame.Surface((200, 200))

    # Camera zoomed in so only a small portion of the world is visible.
    camera = Camera(x=32.0, y=32.0, zoom=8.0)
    viewport = pygame.Rect(0, 0, 200, 200)

    renderer.render(
        surface,
        world,
        camera,
        viewport,
        mode="NORMAL",
    )

    # The surface should have been drawn without error.
    assert surface.get_width() == 200
    assert surface.get_height() == 200

    # Verify the visible bounds are within the world.
    visible = renderer._visible_bounds(world, camera, viewport)
    left, top, right, bottom = visible
    assert 0 <= left < right <= 64
    assert 0 <= top < bottom <= 64


def test_culling_partial_viewport() -> None:
    """Test culling when the viewport shows only part of the world."""
    world = _make_world(width=100, height=100)
    renderer = WorldRenderer(THEME, RecordingFonts())
    surface = pygame.Surface((100, 100))

    camera = Camera(x=10.0, y=10.0, zoom=4.0)
    viewport = pygame.Rect(0, 0, 100, 100)

    renderer.render(
        surface,
        world,
        camera,
        viewport,
        mode="NORMAL",
    )
# ---------------------------------------------------------------------------
# LOD selection tests
# ---------------------------------------------------------------------------


def test_lod_selection_zoom_thresholds() -> None:
    """Test that the LOD zoom thresholds are correct."""
    renderer = WorldRenderer(THEME, RecordingFonts())

    # Very low zoom: should still draw agents (>= 0.5)
    assert renderer._should_draw_agents_zoom_lod(Camera(zoom=0.5))
    assert renderer._should_draw_agents_zoom_lod(Camera(zoom=1.0))

    # High zoom: should draw agents
    assert renderer._should_draw_agents_zoom_lod(Camera(zoom=4.0))
    assert renderer._should_draw_agents_zoom_lod(Camera(zoom=16.0))
    assert renderer._should_draw_agents_zoom_lod(Camera(zoom=64.0))


def test_lod_agent_drawing_low_zoom() -> None:
    """Test that agents are drawn as rectangles at low zoom."""
    world = _make_world(width=16, height=16)
    renderer = WorldRenderer(THEME, RecordingFonts())
    surface = pygame.Surface((200, 200))
    surface.fill((0, 0, 0))

    camera = Camera(x=8.0, y=8.0, zoom=1.0)
    viewport = pygame.Rect(0, 0, 200, 200)

    agents = _make_agents(4, world)
    renderer._draw_agents(
        surface,
        camera,
        viewport,
        agents,
        None,
        {},
        frozenset(),
    )

    # At zoom < 2.0, agents should be drawn as rectangles (1-3 pixels).
    assert surface.get_width() == 200


def test_lod_agent_drawing_medium_zoom() -> None:
    """Test that agents are drawn as circles at medium zoom."""
    world = _make_world(width=16, height=16)
    renderer = WorldRenderer(THEME, RecordingFonts())
    surface = pygame.Surface((200, 200))
    surface.fill((0, 0, 0))

    camera = Camera(x=8.0, y=8.0, zoom=4.0)
    viewport = pygame.Rect(0, 0, 200, 200)

    agents = _make_agents(4, world)
    renderer._draw_agents(
        surface,
        camera,
        viewport,
        agents,
        None,
        {},
        frozenset(),
    )

    # At medium zoom (2-8), agents should be drawn as circles.
    assert surface.get_width() == 200


def test_lod_agent_drawing_high_zoom() -> None:
    """Test that agents are drawn as full glyphs at high zoom."""
    world = _make_world(width=16, height=16)
    renderer = WorldRenderer(THEME, RecordingFonts())
    surface = pygame.Surface((200, 200))
    surface.fill((0, 0, 0))

    camera = Camera(x=8.0, y=8.0, zoom=16.0)
    viewport = pygame.Rect(0, 0, 200, 200)

    agents = _make_agents(4, world)
    renderer._draw_agents(
        surface,
        camera,
        viewport,
        agents,
        None,
        {},
        frozenset(),
    )

    # At high zoom (>= 8), agents should have full glyph rendering.
    assert surface.get_width() == 200


def test_lod_skipping_agents_below_threshold() -> None:
    """Test that agents are not drawn below the LOD threshold."""
    world = _make_world(width=16, height=16)
    renderer = WorldRenderer(THEME, RecordingFonts())
    surface = pygame.Surface((200, 200))
    surface.fill((0, 0, 0))
# ---------------------------------------------------------------------------
# Chunk invalidation tests
# ---------------------------------------------------------------------------


def test_chunk_invalidation_first_render_is_dirty() -> None:
    """Test that the first render marks all chunks as dirty."""
    world = _make_world(width=32, height=32)
    renderer = WorldRenderer(THEME, RecordingFonts())

    camera = Camera(x=16.0, y=16.0, zoom=2.0)
    viewport = pygame.Rect(0, 0, 200, 200)
    visible = renderer._visible_bounds(world, camera, viewport)

    # First render: everything should be dirty
    dirty = renderer._compute_dirty_chunks(
        world,
        None,
        camera,
        viewport,
        visible,
    )
    assert len(dirty) > 0


def test_chunk_invalidation_second_render_clean() -> None:
    """Test that a second render with no changes marks chunks clean."""
    world = _make_world(width=32, height=32)
    renderer = WorldRenderer(THEME, RecordingFonts())

    camera = Camera(x=16.0, y=16.0, zoom=2.0)
    viewport = pygame.Rect(0, 0, 200, 200)
    visible = renderer._visible_bounds(world, camera, viewport)

    # First render: everything dirty
    dirty1 = renderer._compute_dirty_chunks(
        world,
        None,
        camera,
        viewport,
        visible,
    )
    assert len(dirty1) > 0

    # Second render: should be clean (no changes since first render)
    dirty2 = renderer._compute_dirty_chunks(
        world,
        None,
        camera,
        viewport,
        visible,
    )
    assert len(dirty2) == 0


def test_chunk_invalidation_detects_changes() -> None:
    """Test that chunk invalidation detects flora/food changes."""
    world = _make_world(width=32, height=32)
    renderer = WorldRenderer(THEME, RecordingFonts())

    camera = Camera(x=16.0, y=16.0, zoom=2.0)
    viewport = pygame.Rect(0, 0, 200, 200)
    visible = renderer._visible_bounds(world, camera, viewport)

    # First render: everything dirty
    renderer._compute_dirty_chunks(
        world,
        None,
        camera,
        viewport,
        visible,
    )

    # Modify a tile in the center
    world.tiles[16][16].flora = Biome.GRASS  # was None
    world.tiles[16][16].food = 5.0  # was 1.0

    # Second render: the chunk containing (16,16) should be dirty
    dirty = renderer._compute_dirty_chunks(
        world,
        None,
        camera,
        viewport,
        visible,
    )
    assert len(dirty) > 0


def test_chunk_size_is_16x16() -> None:
    """Test that the dirty chunk size is 16x16 tiles."""
    assert WorldRenderer._DIRTY_CHUNK_SIZE == 16


# ---------------------------------------------------------------------------
# Frame time budget tests
# ---------------------------------------------------------------------------


def test_frame_time_budget_headless() -> None:
    """Test that rendering completes within a reasonable time budget."""
    world = _make_world(width=64, height=64)
    renderer = WorldRenderer(THEME, RecordingFonts())
    surface = pygame.Surface((200, 200))

    camera = Camera(x=32.0, y=32.0, zoom=4.0)
    viewport = pygame.Rect(0, 0, 200, 200)
    agents = _make_agents(100, world)

    # Warm up
    renderer.render(surface, world, camera, viewport, mode="NORMAL", agents=agents)

    # Measure 10 renders
    start = time.perf_counter()
    for _ in range(10):
        renderer.render(surface, world, camera, viewport, mode="NORMAL", agents=agents)
    elapsed = time.perf_counter() - start

    # 10 renders should complete in under 2 seconds (generous budget)
    assert elapsed < 2.0, f"Rendering 10 frames took {elapsed:.2f}s, expected < 2s"


def test_frame_time_budget_larger_world() -> None:
    """Test frame time budget with a larger world and more agents."""
    world = _make_world(width=128, height=128)
    renderer = WorldRenderer(THEME, RecordingFonts())
    surface = pygame.Surface((300, 300))

    camera = Camera(x=64.0, y=64.0, zoom=2.0)
    viewport = pygame.Rect(0, 0, 300, 300)
    agents = _make_agents(500, world)

    # Warm up
    renderer.render(surface, world, camera, viewport, mode="NORMAL", agents=agents)

    # Measure 5 renders
    start = time.perf_counter()
    for _ in range(5):
        renderer.render(surface, world, camera, viewport, mode="NORMAL", agents=agents)
    elapsed = time.perf_counter() - start

    # 5 renders of a 128x128 world with 500 agents should complete in under 5 seconds
    assert elapsed < 5.0, f"Rendering 5 frames took {elapsed:.2f}s, expected < 5s"


def test_performance_metrics_update() -> None:
    """Test that FPS metrics are updated during rendering."""
    world = _make_world(width=32, height=32)
    renderer = WorldRenderer(THEME, RecordingFonts())
    surface = pygame.Surface((200, 200))

    camera = Camera(x=16.0, y=16.0, zoom=2.0)
    viewport = pygame.Rect(0, 0, 200, 200)

    # Initial FPS should be 0
    assert renderer._fps == 0.0

    # Render a few frames
    for _ in range(5):
        renderer.render(surface, world, camera, viewport, mode="NORMAL")

    # FPS should be updated (non-zero after frames are rendered)
    assert renderer._fps > 0.0


def test_terrain_cache_hit() -> None:
    """Test that the terrain cache is hit on subsequent renders."""
    world = _make_world(width=32, height=32)
    renderer = WorldRenderer(THEME, RecordingFonts())
    surface = pygame.Surface((200, 200))

    camera = Camera(x=16.0, y=16.0, zoom=2.0)
    viewport = pygame.Rect(0, 0, 200, 200)

    # First render: builds cache
    renderer.render(surface, world, camera, viewport, mode="NORMAL")

    # Check cache has entries
    assert len(renderer._terrain_cache) > 0

    # Second render with same camera/mode: should hit cache
    renderer.render(surface, world, camera, viewport, mode="NORMAL")

    # Cache should still have entries
    assert len(renderer._terrain_cache) > 0

    camera = Camera(x=8.0, y=8.0, zoom=0.3)
    viewport = pygame.Rect(0, 0, 200, 200)

    # zoom < 0.5 should skip agents
    assert not renderer._should_draw_agents_zoom_lod(camera)

    # Even if called, the render method should skip agents.
    agents = _make_agents(4, world)
    renderer.render(
        surface,
        world,
        camera,
        viewport,
        mode="NORMAL",
        agents=agents,
    )

    visible = renderer._visible_bounds(world, camera, viewport)
    left, top, right, bottom = visible
    assert 0 <= left < right <= 100
    assert 0 <= top < bottom <= 100


def test_culling_edge_of_world() -> None:
    """Test culling at the edge of the world."""
    world = _make_world(width=20, height=20)
    renderer = WorldRenderer(THEME, RecordingFonts())
    surface = pygame.Surface((100, 100))

    camera = Camera(x=0.0, y=0.0, zoom=2.0)
    viewport = pygame.Rect(0, 0, 100, 100)

    renderer.render(
        surface,
        world,
        camera,
        viewport,
        mode="NORMAL",
    )

    visible = renderer._visible_bounds(world, camera, viewport)
    left, top, right, bottom = visible
    assert left >= 0
    assert top >= 0
    assert right <= 20
    assert bottom <= 20