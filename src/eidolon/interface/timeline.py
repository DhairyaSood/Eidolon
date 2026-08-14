from __future__ import annotations

import pygame

from eidolon.rendering.theme import Fonts, Theme


class Timeline:
    """Readable technical simulation timeline."""

    def __init__(
        self,
        theme: Theme,
        fonts: Fonts,
    ) -> None:
        self.theme = theme
        self.fonts = fonts

    def render(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        tick: int,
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

        left = rect.x + 22
        right = rect.right - 22

        # ----------------------------------------------------------
        # Header
        # ----------------------------------------------------------

        self._text(
            surface,
            f"TICK  {tick:,}",
            left,
            rect.y + 12,
            size=13,
            color=self.theme.text,
            bold=True,
        )

        self._text(
            surface,
            "SIMULATION TIMELINE",
            left,
            rect.y + 39,
            size=10,
            color=self.theme.text_secondary,
            bold=True,
        )

        # ----------------------------------------------------------
        # Timeline rail
        # ----------------------------------------------------------

        line_start = left + 88
        line_y = rect.y + 58

        pygame.draw.line(
            surface,
            self.theme.border_strong,
            (
                line_start,
                line_y,
            ),
            (
                right,
                line_y,
            ),
            1,
        )

        marker_x = int(
            line_start
            + (
                right - line_start
            )
            * 0.33
        )

        pygame.draw.line(
            surface,
            self.theme.accent,
            (
                marker_x,
                line_y - 11,
            ),
            (
                marker_x,
                line_y + 11,
            ),
            2,
        )

        # ----------------------------------------------------------
        # Tick marks
        # ----------------------------------------------------------

        for index in range(5):
            x = int(
                line_start
                + (
                    right - line_start
                )
                * index
                / 4
            )

            pygame.draw.line(
                surface,
                self.theme.border,
                (
                    x,
                    line_y - 5,
                ),
                (
                    x,
                    line_y + 5,
                ),
                1,
            )

            value = max(
                0,
                tick
                - (
                    400
                    - index * 100
                ),
            )

            self._text(
                surface,
                f"{value:,}",
                x,
                line_y + 11,
                size=10,
                color=self.theme.text_secondary,
                centered=True,
            )

    def _text(
        self,
        surface,
        text,
        x,
        y,
        *,
        size,
        color,
        centered=False,
        bold=False,
    ):
        font = self.fonts.mono(
            size,
            bold=bold,
        )

        rendered = font.render(
            text,
            True,
            color,
        )

        if centered:
            target = rendered.get_rect(
                midtop=(x, y),
            )
        else:
            target = rendered.get_rect(
                topleft=(x, y),
            )

        surface.blit(
            rendered,
            target,
        )