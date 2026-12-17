from __future__ import annotations

from dataclasses import dataclass

import pygame


@dataclass(frozen=True)
class Theme:
    # ------------------------------------------------------------
    # Surfaces
    # ------------------------------------------------------------

    background: tuple[int, int, int] = (12, 14, 12)

    panel: tuple[int, int, int] = (19, 22, 19)
    panel_secondary: tuple[int, int, int] = (15, 18, 16)
    panel_raised: tuple[int, int, int] = (28, 32, 28)
    panel_hover: tuple[int, int, int] = (37, 42, 36)

    # ------------------------------------------------------------
    # Borders
    # ------------------------------------------------------------

    border: tuple[int, int, int] = (43, 48, 42)
    border_strong: tuple[int, int, int] = (62, 69, 58)
    separator: tuple[int, int, int] = (34, 39, 34)

    # ------------------------------------------------------------
    # Typography
    #
    # These are intentionally brighter than the previous version.
    # The UI should remain legible without looking like a debug
    # console.
    # ------------------------------------------------------------

    text: tuple[int, int, int] = (231, 233, 225)
    text_secondary: tuple[int, int, int] = (174, 181, 168)
    text_muted: tuple[int, int, int] = (133, 142, 128)

    # ------------------------------------------------------------
    # Semantic colors
    # ------------------------------------------------------------

    accent: tuple[int, int, int] = (177, 199, 139)
    accent_dim: tuple[int, int, int] = (112, 134, 91)

    info: tuple[int, int, int] = (129, 163, 168)
    warning: tuple[int, int, int] = (198, 167, 113)
    danger: tuple[int, int, int] = (204, 126, 112)

    # ------------------------------------------------------------
    # World
    # ------------------------------------------------------------

    terrain_dark: tuple[int, int, int] = (10, 14, 12)

    grid: tuple[int, int, int] = (31, 39, 33)
    grid_strong: tuple[int, int, int] = (43, 53, 43)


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