from types import SimpleNamespace

import pygame

from eidolon.rendering.camera import Camera
from eidolon.rendering.theme import THEME
from eidolon.rendering.world_renderer import WorldRenderer
from eidolon.world.biome import Biome
from eidolon.world.position import Position
from eidolon.world.world import World


class RecordingFont:
    def __init__(self, rendered: list[str]) -> None:
        self.rendered = rendered

    def render(self, text: str, antialias: bool, color) -> pygame.Surface:
        self.rendered.append(text)
        glyph = pygame.Surface((8, 8), pygame.SRCALPHA)
        glyph.fill((*color, 255))
        return glyph


class RecordingFonts:
    def __init__(self) -> None:
        self.rendered: list[str] = []
        self.sizes: list[int] = []

    def mono(self, size: int, *, bold: bool = False) -> RecordingFont:
        self.sizes.append(size)
        return RecordingFont(self.rendered)


def test_ascii_layer_encodes_biome_and_selected_agent() -> None:
    world = World(2, 1)
    world.tiles[0][0].biome = Biome.GRASS
    world.tiles[0][1].biome = Biome.WATER
    agents = [
        SimpleNamespace(
            id=7,
            alive=True,
            position=Position(0, 0),
        )
    ]
    fonts = RecordingFonts()
    renderer = WorldRenderer(THEME, fonts)
    surface = pygame.Surface((100, 100))

    renderer.render(
        surface,
        world,
        Camera(x=1, y=0.5, zoom=20),
        pygame.Rect(0, 0, 100, 100),
        mode="ASCII",
        agents=agents,
        selected_agent_id=7,
    )

    assert fonts.rendered == ["X", "~"]


def test_ascii_layers_show_resources_and_agent_status_without_terrain() -> None:
    world = World(2, 1)
    world.tiles[0][0].food = 1.0
    world.tiles[0][0].food_capacity = 2.0
    agent = SimpleNamespace(
        id=7,
        alive=True,
        position=Position(1, 0),
    )
    fonts = RecordingFonts()
    renderer = WorldRenderer(THEME, fonts)

    renderer.render(
        pygame.Surface((100, 100)),
        world,
        Camera(x=1, y=0.5, zoom=20),
        pygame.Rect(0, 0, 100, 100),
        mode="ASCII",
        agents=[agent],
        show_terrain=False,
        show_resources=True,
        agent_statuses={agent.id: frozenset({"low_energy"})},
        highlighted_statuses=frozenset({"low_energy"}),
    )

    assert fonts.rendered == ["+", "!"]


def test_regular_terrain_palette_separates_each_biome() -> None:
    world = World(5, 1)
    for tile, biome in zip(
        world.tiles[0],
        Biome,
        strict=True,
    ):
        tile.biome = biome
        tile.elevation = 0.5
        tile.moisture = 0.5
    renderer = WorldRenderer(THEME, RecordingFonts())

    colors = {
        renderer._tile_color(tile, "NORMAL")
        for tile in world.tiles[0]
    }

    assert len(colors) == len(Biome)


def test_ascii_glyphs_remain_screen_sized_at_maximum_zoom() -> None:
    world = World(1, 1)
    world.tiles[0][0].biome = Biome.GRASS
    fonts = RecordingFonts()
    renderer = WorldRenderer(THEME, fonts)

    renderer.render(
        pygame.Surface((128, 128)),
        world,
        Camera(x=0.5, y=0.5, zoom=64),
        pygame.Rect(0, 0, 128, 128),
        mode="ASCII",
    )

    assert fonts.sizes == [20]
