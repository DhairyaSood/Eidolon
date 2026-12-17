from types import SimpleNamespace

import pygame

from eidolon.interface.controls import Controls
from eidolon.interface.ui import UI
from eidolon.rendering.theme import Fonts, THEME
from eidolon.rendering.pygame_renderer import PygameRenderer


def test_controls_expose_zoom_in_and_zoom_out_actions() -> None:
    pygame.font.init()
    controls = Controls(THEME, Fonts())
    surface = pygame.Surface((1400, 64))

    controls.render(
        surface,
        pygame.Rect(0, 0, 1400, 64),
        paused=False,
        speed=1,
        view_mode="NORMAL",
        zoom=1.0,
    )

    assert controls.handle_mouse(
        controls.rects["zoom-in"].center
    ) == "zoom-in"
    assert controls.handle_mouse(
        controls.rects["zoom-out"].center
    ) == "zoom-out"
    assert controls.handle_mouse(
        controls.rects["ascii"].center
    ) == "ascii"


def test_ascii_control_restores_previous_map_layer() -> None:
    renderer = PygameRenderer.__new__(PygameRenderer)
    renderer.view_mode = "TEMPERATURE"

    renderer._apply_control("ascii")
    assert renderer.view_mode == "ASCII"

    renderer._handle_key(pygame.K_a)
    assert renderer.view_mode == "TEMPERATURE"


def test_display_checkbox_toggles_from_mouse_event() -> None:
    renderer = PygameRenderer.__new__(PygameRenderer)
    renderer.display_layers = {"resources": True}
    renderer.display_layer_rects = {
        "resources": pygame.Rect(10, 10, 90, 20),
    }

    renderer.handle_event(
        pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {"button": 1, "pos": (20, 20)},
        )
    )

    assert renderer.display_layers["resources"] is False


def test_display_checkbox_layout_fits_the_layer_bar() -> None:
    pygame.font.init()
    renderer = PygameRenderer.__new__(PygameRenderer)
    renderer.fonts = Fonts()
    renderer.theme = THEME
    renderer.screen = pygame.Surface((1180, 700))
    renderer.ui = UI(1180, 700, THEME)
    renderer.display_layers = {
        "terrain": True,
        "resources": True,
        "agents": True,
        "low_energy": False,
        "hungry": False,
        "mate_ready": False,
        "juvenile": False,
    }
    renderer.display_layer_rects = {}
    layers_rect = renderer.ui.rects["layers"]

    renderer._render_display_layers(layers_rect)

    hitboxes = list(renderer.display_layer_rects.values())
    assert len(hitboxes) == 7
    assert all(layers_rect.contains(hitbox) for hitbox in hitboxes)
    assert all(
        not first.colliderect(second)
        for index, first in enumerate(hitboxes)
        for second in hitboxes[index + 1 :]
    )
    assert layers_rect.bottom < renderer.ui.world_rect.top


def test_birth_pass_pauses_and_reports_its_result() -> None:
    result = SimpleNamespace(
        attempted_pairs=2,
        successful_births=1,
        mutation_events=3,
    )
    simulation = SimpleNamespace(
        run_reproduction_pass=lambda: result,
    )
    renderer = PygameRenderer.__new__(PygameRenderer)
    renderer.paused = False
    renderer._last_simulation = simulation
    renderer._timeline_history_changed = False

    renderer._apply_control("birth-pass")

    assert renderer.paused is True
    assert renderer._timeline_history_changed is True
    assert renderer._last_birth_pass_feedback == (
        "Last pass: 2 pairs, 1 birth, 3 mutations"
    )
