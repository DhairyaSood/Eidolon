from __future__ import annotations

from dataclasses import dataclass

import pygame


@dataclass(frozen=True)
class Theme:
    # ------------------------------------------------------------
    # Surfaces
    # ------------------------------------------------------------

    background: tuple[int, int, int] = (7, 9, 13)

    panel: tuple[int, int, int] = (14, 17, 22)
    panel_secondary: tuple[int, int, int] = (10, 13, 18)
    panel_raised: tuple[int, int, int] = (21, 25, 32)
    panel_hover: tuple[int, int, int] = (27, 32, 39)

    # ------------------------------------------------------------
    # Borders
    # ------------------------------------------------------------

    border: tuple[int, int, int] = (36, 43, 52)
    border_strong: tuple[int, int, int] = (55, 65, 77)
    separator: tuple[int, int, int] = (30, 36, 44)

    # ------------------------------------------------------------
    # Typography
    #
    # These are intentionally brighter than the previous version.
    # The UI should remain legible without looking like a debug
    # console.
    # ------------------------------------------------------------

    text: tuple[int, int, int] = (242, 244, 247)
    text_secondary: tuple[int, int, int] = (191, 198, 208)
    text_muted: tuple[int, int, int] = (126, 136, 149)

    # ------------------------------------------------------------
    # Semantic colors
    # ------------------------------------------------------------

    accent: tuple[int, int, int] = (124, 255, 178)
    accent_dim: tuple[int, int, int] = (82, 168, 121)

    info: tuple[int, int, int] = (114, 167, 255)
    warning: tuple[int, int, int] = (255, 184, 94)
    danger: tuple[int, int, int] = (255, 95, 95)

    # ------------------------------------------------------------
    # World
    # ------------------------------------------------------------

    terrain_dark: tuple[int, int, int] = (9, 13, 17)

    grid: tuple[int, int, int] = (30, 38, 45)
    grid_strong: tuple[int, int, int] = (42, 51, 59)


THEME = Theme()


class Fonts:
    """Centralized Pygame font provider.

    UI labels use a modern sans-serif.
    Technical values use a monospace font.

    Sizes are deliberately kept large enough for crisp rendering
    at common desktop resolutions.
    """

    def __init__(self) -> None:
        pygame.font.init()

        self._cache: dict[
            tuple[str | None, int, bool],
            pygame.font.Font,
        ] = {}

        # Windows-first choices.
        self.ui_name = (
            pygame.font.match_font("segoeui")
            or pygame.font.match_font("arial")
            or pygame.font.match_font("dejavusans")
        )

        self.mono_name = (
            pygame.font.match_font("consolas")
            or pygame.font.match_font("couriernew")
            or pygame.font.match_font("dejavusansmono")
        )

    def ui(
        self,
        size: int,
        *,
        bold: bool = False,
    ) -> pygame.font.Font:
        return self._get(
            self.ui_name,
            size,
            bold,
        )

    def mono(
        self,
        size: int,
        *,
        bold: bool = False,
    ) -> pygame.font.Font:
        return self._get(
            self.mono_name,
            size,
            bold,
        )

    def _get(
        self,
        name: str | None,
        size: int,
        bold: bool,
    ) -> pygame.font.Font:
        key = (
            name,
            size,
            bold,
        )

        if key not in self._cache:
            font = pygame.font.Font(
                name,
                size,
            )

            font.set_bold(bold)

            self._cache[key] = font

        return self._cache[key]