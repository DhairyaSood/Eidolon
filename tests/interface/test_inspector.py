from types import SimpleNamespace

import pygame
import pytest

from eidolon.config import CONFIG
from eidolon.interface.inspector import Inspector
from eidolon.rendering.agent_renderer import (
    MATE_READY,
    classify_agent_statuses,
)
from eidolon.rendering.theme import Fonts, THEME
from eidolon.rendering.pygame_renderer import PygameRenderer
from eidolon.world.biome import Biome
from eidolon.world.position import Position
from eidolon.world.world import World


def test_world_summary_reports_environment_resources_and_demography() -> None:
    world = World(2, 1)
    world.tiles[0][0].biome = Biome.GRASS
    world.tiles[0][0].elevation = 0.2
    world.tiles[0][0].temperature = 0.4
    world.tiles[0][0].moisture = 0.6
    world.tiles[0][0].food = 2
    world.tiles[0][0].food_capacity = 4
    world.tiles[0][0].food_growth_rate = 0.1
    world.tiles[0][1].biome = Biome.WATER
    world.tiles[0][1].elevation = 0.6
    world.tiles[0][1].temperature = 0.8
    world.tiles[0][1].moisture = 0.2

    simulation = SimpleNamespace(
        world=world,
        agents=[
            SimpleNamespace(
                id=1,
                alive=True,
                age=10,
                energy=20,
                hunger=80,
                phenotype=None,
            ),
            SimpleNamespace(
                id=2,
                alive=False,
                age=20,
                energy=0,
                hunger=100,
                phenotype=None,
            ),
        ],
        clock=SimpleNamespace(tick=5),
        population_lifecycle=SimpleNamespace(births=3),
        config=CONFIG,
    )
    inspector = Inspector(THEME, Fonts())

    summary = inspector._world_summary(simulation)

    assert summary["dead"] == 1
    assert summary["low_energy"] == 1
    assert summary["hungry"] == 1
    assert summary["mate_ready"] == 0
    assert summary["juveniles"] == 1
    assert summary["mean_age"] == 10
    assert summary["mean_energy"] == 20
    assert summary["elevation"] == 0.4
    assert summary["temperature"] == pytest.approx(0.6)
    assert summary["moisture"] == pytest.approx(0.4)
    assert summary["food"] == 2
    assert summary["capacity"] == 4
    assert summary["reserve"] == 50
    assert summary["growth"] == pytest.approx(0.05)
    assert summary["biomes"] == {
        Biome.WATER: 1,
        Biome.GRASS: 1,
        Biome.FOREST: 0,
        Biome.DESERT: 0,
        Biome.TUNDRA: 0,
    }


def test_inspector_scroll_stays_within_content_bounds() -> None:
    inspector = Inspector(THEME, Fonts())
    inspector._max_scroll = 100

    inspector.scroll(-1)
    assert inspector.scroll_offset == 48

    inspector.scroll(-5)
    assert inspector.scroll_offset == 100

    inspector.scroll(5)
    assert inspector.scroll_offset == 0


def test_mate_ready_status_uses_reproduction_eligibility() -> None:
    agent = SimpleNamespace(
        id=1,
        alive=True,
        age=CONFIG.reproduction.maturity_age,
        energy=(
            CONFIG.reproduction.parent_energy_cost
            + CONFIG.reproduction.minimum_energy_after_cost
        ),
        hunger=0,
        phenotype=object(),
        reproductive_drive=1.0,
        last_reproduction_tick=None,
    )
    simulation = SimpleNamespace(
        agents=[agent],
        clock=SimpleNamespace(tick=100),
        config=CONFIG,
    )

    statuses = classify_agent_statuses(simulation)

    assert MATE_READY in statuses[agent.id]


def test_mouse_wheel_scrolls_the_inspector_panel() -> None:
    renderer = PygameRenderer.__new__(PygameRenderer)
    scroll_amounts = []
    renderer.ui = SimpleNamespace(
        inspector_rect=pygame.Rect(10, 10, 100, 100),
    )
    renderer.inspector = SimpleNamespace(
        scroll=scroll_amounts.append,
    )

    renderer.handle_event(
        pygame.event.Event(
            pygame.MOUSEWHEEL,
            {"x": 0, "y": -1, "pos": (20, 20)},
        )
    )

    assert scroll_amounts == [-1]


def test_selected_agent_record_includes_local_environment() -> None:
    rendered_text: list[str] = []

    class RecordingFont:
        def render(self, text, antialias, color):
            rendered_text.append(text)
            return pygame.Surface((max(1, len(text) * 6), 12), pygame.SRCALPHA)

    class RecordingFonts:
        def ui(self, size, *, bold=False):
            return RecordingFont()

        def mono(self, size, *, bold=False):
            return RecordingFont()

    world = World(1, 1)
    tile = world.tiles[0][0]
    tile.biome = Biome.FOREST
    tile.elevation = 0.42
    tile.temperature = 0.55
    tile.moisture = 0.60
    tile.food = 2
    tile.food_capacity = 4
    agent = SimpleNamespace(
        id=1,
        alive=True,
        identity=SimpleNamespace(
            agent_id=1,
            birth_tick=0,
            generation=0,
            parent_ids=(),
        ),
        phenotype=SimpleNamespace(
            vision_radius=3,
            sex=SimpleNamespace(value="female"),
            metabolic_rate=0.9,
            feeding_efficiency=1.1,
        ),
        last_reproduction_tick=None,
        reproductive_drive=0.25,
        age=20,
        energy=50,
        hunger=25,
        position=Position(0, 0),
        recent_positions=[],
    )
    simulation = SimpleNamespace(
        world=world,
        clock=SimpleNamespace(tick=10),
        config=SimpleNamespace(
            reproduction=SimpleNamespace(
                cooldown_ticks=30,
                maturity_age=20,
            ),
            needs=SimpleNamespace(
                maximum_energy=100,
                maximum_hunger=100,
            ),
        ),
    )

    Inspector(THEME, RecordingFonts()).render(
        pygame.Surface((400, 600)),
        pygame.Rect(0, 0, 320, 500),
        simulation,
        agent,
    )

    assert "Forest" in rendered_text
    assert "0.42" in rendered_text
    assert "0.55" in rendered_text
    assert "0.60" in rendered_text
    assert "2.0 / 4.0" in rendered_text
