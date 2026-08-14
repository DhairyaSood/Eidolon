from __future__ import annotations

import pygame

from eidolon.rendering.theme import Fonts, Theme


class Inspector:
    """Agent and world observability panel."""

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
        simulation,
        selected_agent,
    ) -> None:
        pygame.draw.rect(
            surface,
            self.theme.panel,
            rect,
        )

        pygame.draw.rect(
            surface,
            self.theme.border,
            rect,
            1,
        )

        x = rect.x + 20
        right = rect.right - 20
        y = rect.y + 18

        self._text(
            surface,
            "OBSERVER",
            x,
            y,
            size=18,
            color=self.theme.text,
            font_kind="ui",
            bold=True,
        )

        y += 38

        pygame.draw.line(
            surface,
            self.theme.separator,
            (x, y),
            (right, y),
            1,
        )

        y += 22

        if selected_agent is None:
            self._text(
                surface,
                "SELECT AN AGENT",
                x,
                y,
                size=12,
                color=self.theme.text_secondary,
                font_kind="ui",
                bold=True,
            )

            self._text(
                surface,
                "CLICK AN AGENT IN THE WORLD",
                x,
                y + 25,
                size=10,
                color=self.theme.text_muted,
                font_kind="ui",
            )

            y += 78

            y = self._section(
                surface,
                "WORLD STATE",
                x,
                y,
            )

            y = self._metric(
                surface,
                "POPULATION",
                str(
                    self._population(
                        simulation
                    )
                ),
                x,
                y,
            )

            y = self._metric(
                surface,
                "FOOD",
                self._food_status(
                    simulation
                ),
                x,
                y,
            )

            self._metric(
                surface,
                "TICK",
                f"{simulation.clock.tick:,}",
                x,
                y,
            )

            self._footer(
                surface,
                rect,
            )

            return

        self._text(
            surface,
            f"AGENT / {selected_agent.id:06d}",
            x,
            y,
            size=16,
            color=self.theme.text,
            font_kind="mono",
            bold=True,
        )

        status = (
            "ALIVE"
            if selected_agent.alive
            else "DEAD"
        )

        self._text(
            surface,
            status,
            right,
            y + 3,
            size=10,
            color=(
                self.theme.accent
                if selected_agent.alive
                else self.theme.danger
            ),
            font_kind="mono",
            right_aligned=True,
            bold=True,
        )

        y += 38

        pygame.draw.line(
            surface,
            self.theme.separator,
            (x, y),
            (right, y),
            1,
        )

        y += 22

        y = self._section(
            surface,
            "STATE",
            x,
            y,
        )

        y = self._bar_metric(
            surface,
            "ENERGY",
            selected_agent.energy / 100.0,
            f"{selected_agent.energy:0.1f}",
            x,
            y,
            self.theme.accent,
        )

        y = self._bar_metric(
            surface,
            "HUNGER",
            selected_agent.hunger / 100.0,
            f"{selected_agent.hunger:0.1f}",
            x,
            y,
            self.theme.warning,
        )

        y = self._metric(
            surface,
            "AGE",
            str(selected_agent.age),
            x,
            y,
        )

        y += 12

        y = self._section(
            surface,
            "LOCATION",
            x,
            y,
        )

        y = self._metric(
            surface,
            "POSITION",
            (
                f"({selected_agent.position.x:02d}, "
                f"{selected_agent.position.y:02d})"
            ),
            x,
            y,
        )

        y = self._metric(
            surface,
            "VISION",
            str(selected_agent.vision_radius),
            x,
            y,
        )

        y += 12

        y = self._section(
            surface,
            "RECENT MOVEMENT",
            x,
            y,
        )

        positions = list(
            selected_agent.recent_positions
        )

        if not positions:
            self._text(
                surface,
                "NO RECENT PATH DATA",
                x,
                y,
                size=10,
                color=self.theme.text_muted,
                font_kind="ui",
            )
        else:
            for index, position in enumerate(
                positions[-5:],
                start=1,
            ):
                self._text(
                    surface,
                    f"{index:02d}",
                    x,
                    y,
                    size=10,
                    color=self.theme.text_muted,
                    font_kind="mono",
                )

                self._text(
                    surface,
                    (
                        f"({position.x:02d}, "
                        f"{position.y:02d})"
                    ),
                    x + 34,
                    y,
                    size=11,
                    color=self.theme.text_secondary,
                    font_kind="mono",
                )

                y += 23

        self._footer(
            surface,
            rect,
        )

    # ------------------------------------------------------------------
    # Drawing helpers
    # ------------------------------------------------------------------

    def _section(
        self,
        surface,
        text,
        x,
        y,
    ):
        self._text(
            surface,
            text,
            x,
            y,
            size=10,
            color=self.theme.text_muted,
            font_kind="ui",
            bold=True,
        )

        return y + 26

    def _metric(
        self,
        surface,
        label,
        value,
        x,
        y,
    ):
        self._text(
            surface,
            label,
            x,
            y,
            size=11,
            color=self.theme.text_secondary,
            font_kind="ui",
        )

        self._text(
            surface,
            value,
            x + 145,
            y,
            size=11,
            color=self.theme.text,
            font_kind="mono",
            bold=True,
        )

        return y + 29

    def _bar_metric(
        self,
        surface,
        label,
        ratio,
        value,
        x,
        y,
        color,
    ):
        ratio = max(
            0.0,
            min(
                1.0,
                ratio,
            ),
        )

        self._text(
            surface,
            label,
            x,
            y,
            size=11,
            color=self.theme.text_secondary,
            font_kind="ui",
        )

        self._text(
            surface,
            value,
            x + 145,
            y,
            size=11,
            color=self.theme.text,
            font_kind="mono",
            bold=True,
        )

        y += 20

        width = min(
            215,
            surface.get_width() // 2,
        )

        height = 6

        track = pygame.Rect(
            x,
            y,
            width,
            height,
        )

        pygame.draw.rect(
            surface,
            self.theme.panel_raised,
            track,
            border_radius=3,
        )

        fill = pygame.Rect(
            x,
            y,
            max(
                2,
                int(
                    width * ratio
                ),
            ),
            height,
        )

        pygame.draw.rect(
            surface,
            color,
            fill,
            border_radius=3,
        )

        return y + 27

    def _footer(
        self,
        surface,
        rect,
    ):
        y = rect.bottom - 48

        x = rect.x + 20
        right = rect.right - 20

        pygame.draw.line(
            surface,
            self.theme.separator,
            (x, y - 12),
            (right, y - 12),
            1,
        )

        self._text(
            surface,
            "CLICK WORLD · SELECT",
            x,
            y + 2,
            size=10,
            color=self.theme.text_muted,
            font_kind="ui",
        )

        self._text(
            surface,
            "F · FOLLOW",
            right,
            y + 2,
            size=10,
            color=self.theme.text_muted,
            font_kind="mono",
            right_aligned=True,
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
        font_kind,
        right_aligned=False,
        bold=False,
    ):
        if font_kind == "mono":
            font = self.fonts.mono(
                size,
                bold=bold,
            )
        else:
            font = self.fonts.ui(
                size,
                bold=bold,
            )

        rendered = font.render(
            text,
            True,
            color,
        )

        if right_aligned:
            target = rendered.get_rect(
                topright=(x, y),
            )
        else:
            target = rendered.get_rect(
                topleft=(x, y),
            )

        surface.blit(
            rendered,
            target,
        )

    @staticmethod
    def _population(simulation):
        return sum(
            1
            for agent in simulation.agents
            if agent.alive
        )

    @staticmethod
    def _food_status(simulation):
        total = 0.0
        capacity = 0.0

        for row in simulation.world.tiles:
            for tile in row:
                total += max(
                    0.0,
                    tile.food,
                )

                capacity += max(
                    0.0,
                    tile.food_capacity,
                )

        if capacity <= 0:
            return "N/A"

        return f"{total / capacity * 100:0.1f}%"