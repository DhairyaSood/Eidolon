from __future__ import annotations

import pygame

from eidolon.rendering.theme import Fonts, Theme


class Timeline:
    """Readable technical simulation timeline."""

    SCRUB_TOLERANCE = 14

    def __init__(
        self,
        theme: Theme,
        fonts: Fonts,
    ) -> None:
        self.theme = theme
        self.fonts = fonts
        self._dragging = False
        self.preview_tick: int | None = None

    def render(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        tick: int,
        start_tick: int,
        end_tick: int,
    ) -> None:
        if end_tick < start_tick:
            raise ValueError("Timeline end tick cannot precede its start tick.")

        display_tick = (
            self.preview_tick
            if self.preview_tick is not None
            else tick
        )
        display_tick = max(start_tick, min(end_tick, display_tick))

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

        left = rect.x + 20
        right = rect.right - 22

        # ----------------------------------------------------------
        # Header
        # ----------------------------------------------------------

        self._text(
            surface,
            (
                f"Preview  {display_tick:,}"
                if self.preview_tick is not None
                else "History"
            ),
            left,
            rect.y + 10,
            size=14,
            color=self.theme.text,
            bold=True,
        )

        self._text(
            surface,
            "Release to seek" if self.preview_tick is not None else "Drag to seek",
            left,
            rect.y + 38,
            size=10,
            color=self.theme.text_muted,
        )

        # ----------------------------------------------------------
        # Timeline rail
        # ----------------------------------------------------------

        line_start = left + 154
        line_y = rect.y + 42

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

        progress = (
            0.0
            if start_tick == end_tick
            else (display_tick - start_tick)
            / (end_tick - start_tick)
        )
        marker_x = round(
            line_start
            + (right - line_start) * progress
        )

        pygame.draw.line(
            surface,
            self.theme.accent,
            (
                marker_x,
                line_y - 8,
            ),
            (
                marker_x,
                line_y + 8,
            ),
            2,
        )

        # ----------------------------------------------------------
        # Tick marks
        # ----------------------------------------------------------

        tick_range = end_tick - start_tick
        for index in range(5):
            x = round(
                line_start
                + (right - line_start) * index / 4
            )

            pygame.draw.line(
                surface,
                self.theme.border,
                (
                    x,
                    line_y - 4,
                ),
                (
                    x,
                    line_y + 4,
                ),
                1,
            )

            value = (
                start_tick
                + round(tick_range * index / 4)
            )

            self._text(
                surface,
                f"{value:,}",
                x,
                line_y + 9,
                size=9,
                color=self.theme.text_secondary,
                centered=True,
            )

    def begin_scrub(
        self,
        position: tuple[int, int],
        rect: pygame.Rect,
        start_tick: int,
        end_tick: int,
    ) -> bool:
        line_start, right, line_y = self._rail_geometry(rect)
        if (
            not line_start <= position[0] <= right
            or abs(position[1] - line_y) > self.SCRUB_TOLERANCE
        ):
            return False

        self._dragging = True
        self.preview_tick = self.tick_at_position(
            position[0],
            rect,
            start_tick,
            end_tick,
        )
        return True

    def update_scrub(
        self,
        position: tuple[int, int],
        rect: pygame.Rect,
        start_tick: int,
        end_tick: int,
    ) -> int | None:
        if not self._dragging:
            return None

        self.preview_tick = self.tick_at_position(
            position[0],
            rect,
            start_tick,
            end_tick,
        )
        return self.preview_tick

    def finish_scrub(self) -> int | None:
        if not self._dragging:
            return None

        target_tick = self.preview_tick
        self._dragging = False
        self.preview_tick = None
        return target_tick

    @property
    def is_scrubbing(self) -> bool:
        return self._dragging

    @classmethod
    def tick_at_position(
        cls,
        x: int,
        rect: pygame.Rect,
        start_tick: int,
        end_tick: int,
    ) -> int:
        if end_tick < start_tick:
            raise ValueError("Timeline end tick cannot precede its start tick.")

        line_start, right, _ = cls._rail_geometry(rect)
        ratio = max(
            0.0,
            min(1.0, (x - line_start) / (right - line_start)),
        )
        return round(start_tick + (end_tick - start_tick) * ratio)

    @staticmethod
    def _rail_geometry(
        rect: pygame.Rect,
    ) -> tuple[int, int, int]:
        return rect.x + 174, rect.right - 22, rect.y + 42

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