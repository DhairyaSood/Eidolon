from __future__ import annotations

import pygame

from eidolon.config import CONFIG
from eidolon.rendering.theme import Fonts, Theme


class Controls:
    """
    Bottom simulation controls.
    """

    def __init__(
        self,
        theme: Theme,
        fonts: Fonts,
    ) -> None:
        self.theme = theme
        self.fonts = fonts

        self.rects: dict[str, pygame.Rect] = {}

    def render(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        paused: bool,
        speed: int,
        view_mode: str,
        zoom: float,
    ) -> None:

        pygame.draw.rect(
            surface,
            self.theme.panel_secondary,
            rect,
        )

        pygame.draw.line(
            surface,
            self.theme.border,
            rect.topleft,
            rect.topright,
            1,
        )

        self.rects.clear()

        x = rect.x + 20
        button_y = rect.centery - 14

        self._button(
            surface,
            "Play" if paused else "Pause",
            x,
            button_y,
            82,
            key="toggle",
            active=not paused,
        )

        x += 90

        for speed_value in (
            CONFIG.run.simulation_speed_presets
        ):
            self._button(
                surface,
                f"{speed_value}×",
                x,
                button_y,
                52,
                key=f"speed:{speed_value}",
                active=speed == speed_value,
            )

            x += 58

        x += 4

        self._button(
            surface,
            "Step",
            x,
            button_y,
            54,
            key="step",
        )

        x += 60

        self._button(
            surface,
            "Fit",
            x,
            button_y,
            48,
            key="fit",
        )

        x += 54

        self._button(
            surface,
            "Center",
            x,
            button_y,
            66,
            key="center",
        )

        x += 72

        self._button(
            surface,
            "Birth pass",
            x,
            button_y,
            84,
            key="birth-pass",
        )

        x += 90

        self._button(
            surface,
            "Map" if view_mode == "ASCII" else "ASCII",
            x,
            button_y,
            58,
            key="ascii",
            active=view_mode == "ASCII",
        )

        x += 64

        self._button(
            surface,
            "-",
            x,
            button_y,
            30,
            key="zoom-out",
        )

        x += 36

        self._button(
            surface,
            "+",
            x,
            button_y,
            30,
            key="zoom-in",
        )

        right = rect.right - 20
        view_label = (
            "ASCII"
            if view_mode == "ASCII"
            else view_mode.title()
        )

        self._text(
            surface,
            f"View  {view_label}",
            right,
            rect.y + 8,
            size=12,
            color=self.theme.text_secondary,
            right_aligned=True,
        )

        self._text(
            surface,
            f"Zoom  {zoom:0.1f}×",
            right,
            rect.y + 30,
            size=11,
            color=self.theme.text_muted,
            right_aligned=True,
        )

    def handle_mouse(
        self,
        pos: tuple[int, int],
    ) -> str | None:
        for key, button_rect in self.rects.items():
            if button_rect.collidepoint(pos):
                return key

        return None

    def _button(
        self,
        surface: pygame.Surface,
        text: str,
        x: int,
        y: int,
        width: int,
        *,
        key: str,
        active: bool = False,
    ) -> None:

        button_rect = pygame.Rect(
            x,
            y,
            width,
            28,
        )

        self.rects[key] = button_rect

        fill = self.theme.panel_hover if active else self.theme.panel_raised
        border = self.theme.border_strong if active else self.theme.border

        text_color = (
            self.theme.accent
            if active
            else self.theme.text_secondary
        )

        pygame.draw.rect(
            surface,
            fill,
            button_rect,
            border_radius=4,
        )

        pygame.draw.rect(
            surface,
            border,
            button_rect,
            1,
            border_radius=4,
        )

        if active:
            pygame.draw.line(
                surface,
                self.theme.accent,
                (button_rect.x + 5, button_rect.y + 6),
                (button_rect.x + 5, button_rect.bottom - 6),
                2,
            )

        rendered = self.fonts.ui(
            12,
            bold=active,
        ).render(
            text,
            True,
            text_color,
        )

        surface.blit(
            rendered,
            rendered.get_rect(
                center=(button_rect.centerx + (2 if active else 0), button_rect.centery),
            ),
        )

    def _text(
        self,
        surface: pygame.Surface,
        text: str,
        x: int,
        y: int,
        *,
        right_aligned: bool,
        size: int,
        color: tuple[int, int, int],
    ) -> None:

        rendered = self.fonts.mono(
            size,
        ).render(
            text,
            True,
            color,
        )

        target = (
            rendered.get_rect(
                topright=(x, y)
            )
            if right_aligned
            else rendered.get_rect(
                topleft=(x, y)
            )
        )

        surface.blit(
            rendered,
            target,
        )