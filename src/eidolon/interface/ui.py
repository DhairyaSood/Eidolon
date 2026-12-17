from __future__ import annotations

import pygame

from eidolon.rendering.theme import Fonts, Theme


class UI:
    """Responsive desktop layout and shared text primitives."""

    TOP_BAR_HEIGHT = 64
    LAYER_BAR_HEIGHT = 40
    TIMELINE_HEIGHT = 76
    CONTROLS_HEIGHT = 56

    MIN_INSPECTOR_WIDTH = 320
    MAX_INSPECTOR_WIDTH = 380

    OUTER_MARGIN = 16
    PANEL_GAP = 12

    def __init__(
        self,
        width: int,
        height: int,
        theme: Theme,
    ) -> None:
        self.theme = theme
        self.fonts = Fonts()

        self.width = width
        self.height = height

        self.rects: dict[str, pygame.Rect] = {}

        self.world_rect = pygame.Rect(
            0,
            0,
            1,
            1,
        )

        self.inspector_rect = pygame.Rect(
            0,
            0,
            1,
            1,
        )

        self.resize(
            width,
            height,
        )

    def resize(
        self,
        width: int,
        height: int,
    ) -> None:
        self.width = width
        self.height = height

        outer = self.OUTER_MARGIN
        gap = self.PANEL_GAP

        top = pygame.Rect(
            0,
            0,
            width,
            self.TOP_BAR_HEIGHT,
        )

        controls_y = (
            height
            - self.CONTROLS_HEIGHT
        )

        timeline_y = (
            controls_y
            - self.TIMELINE_HEIGHT
        )

        timeline = pygame.Rect(
            0,
            timeline_y,
            width,
            self.TIMELINE_HEIGHT,
        )

        controls = pygame.Rect(
            0,
            controls_y,
            width,
            self.CONTROLS_HEIGHT,
        )

        workspace_top = (
            self.TOP_BAR_HEIGHT
            + outer
        )

        layers = pygame.Rect(
            outer,
            workspace_top,
            width - outer * 2,
            self.LAYER_BAR_HEIGHT,
        )

        world_top = (
            workspace_top
            + self.LAYER_BAR_HEIGHT
            + 8
        )

        workspace_bottom = (
            timeline_y
            - outer
        )

        workspace_height = max(
            200,
            workspace_bottom
            - world_top,
        )

        inspector_width = min(
            self.MAX_INSPECTOR_WIDTH,
            max(
                self.MIN_INSPECTOR_WIDTH,
                int(width * 0.22),
            ),
        )

        world_width = max(
            320,
            width
            - (
                outer * 2
                + gap
                + inspector_width
            ),
        )

        self.rects = {
            "top": top,
            "layers": layers,
            "timeline": timeline,
            "controls": controls,
        }

        self.world_rect = pygame.Rect(
            outer,
            world_top,
            world_width,
            workspace_height,
        )

        self.inspector_rect = pygame.Rect(
            self.world_rect.right + gap,
            world_top,
            inspector_width,
            workspace_height,
        )

    # ------------------------------------------------------------------
    # Text helpers
    # ------------------------------------------------------------------

    def draw_label(
        self,
        surface: pygame.Surface,
        text: str,
        x: int,
        y: int,
        *,
        mono: bool = False,
        size: int = 13,
        color: tuple[int, int, int] | None = None,
        bold: bool = False,
    ) -> None:
        font = (
            self.fonts.mono(size, bold=bold)
            if mono
            else self.fonts.ui(size, bold=bold)
        )

        rendered = font.render(
            text,
            True,
            color or self.theme.text,
        )

        surface.blit(
            rendered,
            (x, y),
        )

    def draw_right_label(
        self,
        surface: pygame.Surface,
        text: str,
        x: int,
        y: int,
        *,
        mono: bool = False,
        size: int = 13,
        color: tuple[int, int, int] | None = None,
        bold: bool = False,
    ) -> None:
        font = (
            self.fonts.mono(size, bold=bold)
            if mono
            else self.fonts.ui(size, bold=bold)
        )

        rendered = font.render(
            text,
            True,
            color or self.theme.text,
        )

        surface.blit(
            rendered,
            rendered.get_rect(
                topright=(x, y),
            ),
        )

    def draw_centered_label(
        self,
        surface: pygame.Surface,
        text: str,
        rect: pygame.Rect,
        *,
        mono: bool = False,
        size: int = 13,
        color: tuple[int, int, int] | None = None,
        bold: bool = False,
    ) -> None:
        font = (
            self.fonts.mono(size, bold=bold)
            if mono
            else self.fonts.ui(size, bold=bold)
        )

        rendered = font.render(
            text,
            True,
            color or self.theme.text,
        )

        surface.blit(
            rendered,
            rendered.get_rect(
                center=rect.center,
            ),
        )