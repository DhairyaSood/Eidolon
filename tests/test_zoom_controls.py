import pygame

from eidolon.interface.controls import Controls
from eidolon.rendering.theme import Fonts, THEME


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
