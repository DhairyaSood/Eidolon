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
                str(self._population(simulation)),
                x,
                y,
            )

            y = self._metric(
                surface,
                "FOOD",
                self._food_status(simulation),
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

        y += 20

        # --------------------------------------------------------------
        # Identity
        # --------------------------------------------------------------

        y = self._section(
            surface,
            "IDENTITY",
            x,
            y,
        )

        identity = selected_agent.identity

        y = self._metric(
            surface,
            "ID",
            str(identity.agent_id),
            x,
            y,
        )

        y = self._metric(
            surface,
            "BIRTH TICK",
            f"{identity.birth_tick:,}",
            x,
            y,
        )

        y = self._metric(
            surface,
            "GENERATION",
            str(identity.generation),
            x,
            y,
        )

        parent_ids = (
            ", ".join(str(value) for value in identity.parent_ids)
            if identity.parent_ids
            else "NONE"
        )
        y = self._metric(
            surface,
            "PARENTS",
            parent_ids,
            x,
            y,
        )

        y += 4

        # --------------------------------------------------------------
        # Phenotype
        # --------------------------------------------------------------

        y = self._section(
            surface,
            "PHENOTYPE",
            x,
            y,
        )

        phenotype = selected_agent.phenotype

        y = self._metric(
            surface,
            "VISION",
            str(phenotype.vision_radius),
            x,
            y,
        )

        y = self._metric(
            surface,
            "SEX",
            phenotype.sex.value.upper(),
            x,
            y,
        )

        y = self._metric(
            surface,
            "METABOLISM",
            f"{phenotype.metabolic_rate:0.2f}",
            x,
            y,
        )

        y = self._metric(
            surface,
            "FEEDING",
            f"{phenotype.feeding_efficiency:0.2f}",
            x,
            y,
        )

        y += 4

        # --------------------------------------------------------------
        # Reproduction
        # --------------------------------------------------------------

        y = self._section(
            surface,
            "REPRODUCTION",
            x,
            y,
        )

        last_tick = selected_agent.last_reproduction_tick
        y = self._metric(
            surface,
            "LAST SUCCESS",
            (
                f"{last_tick:,}"
                if last_tick is not None
                else "NEVER"
            ),
            x,
            y,
        )

        cooldown_remaining = 0
        if last_tick is not None:
            elapsed = (
                simulation.clock.tick - last_tick
            )
            cooldown_remaining = max(
                0,
                simulation.config.reproduction.cooldown_ticks
                - elapsed,
            )
        y = self._metric(
            surface,
            "COOLDOWN",
            str(cooldown_remaining),
            x,
            y,
        )

        newborn_age = selected_agent.age
        y = self._metric(
            surface,
            "LIFE STAGE",
            (
                "NEWBORN"
                if newborn_age is not None
                and newborn_age <= 20
                else "ADULT"
                if (
                    newborn_age is not None
                    and newborn_age
                    >= simulation.config.reproduction.maturity_age
                )
                else "JUVENILE"
            ),
            x,
            y,
        )

        y += 4

        # --------------------------------------------------------------
        # State
        # --------------------------------------------------------------

        y = self._section(
            surface,
            "STATE",
            x,
            y,
        )

        energy_ratio = (
            selected_agent.energy
            / self._maximum_energy(simulation)
        )

        hunger_ratio = (
            selected_agent.hunger
            / self._maximum_hunger(simulation)
        )

        y = self._bar_metric(
            surface,
            "ENERGY",
            energy_ratio,
            f"{selected_agent.energy:0.1f}",
            x,
            y,
            self.theme.accent,
        )

        y = self._bar_metric(
            surface,
            "HUNGER",
            hunger_ratio,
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

        y += 4

        # --------------------------------------------------------------
        # Location
        # --------------------------------------------------------------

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

        # --------------------------------------------------------------
        # Recent movement
        # --------------------------------------------------------------

        y += 4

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
            available_height = max(
                0,
                rect.bottom
                - y
                - 60,
            )

            max_rows = max(
                1,
                min(
                    5,
                    available_height // 23,
                ),
            )

            for index, position in enumerate(
                positions[-max_rows:],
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
        surface: pygame.Surface,
        text: str,
        x: int,
        y: int,
    ) -> int:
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
        surface: pygame.Surface,
        label: str,
        value: str,
        x: int,
        y: int,
    ) -> int:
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
        surface: pygame.Surface,
        label: str,
        ratio: float,
        value: str,
        x: int,
        y: int,
        color: tuple[int, int, int],
    ) -> int:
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
        surface: pygame.Surface,
        rect: pygame.Rect,
    ) -> None:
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
        surface: pygame.Surface,
        text: str,
        x: int,
        y: int,
        *,
        size: int,
        color: tuple[int, int, int],
        font_kind: str,
        right_aligned: bool = False,
        bold: bool = False,
    ) -> None:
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
    def _population(simulation) -> int:
        return sum(
            1
            for agent in simulation.agents
            if agent.alive
        )

    @staticmethod
    def _food_status(simulation) -> str:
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

        return (
            f"{total / capacity * 100:0.1f}%"
        )

    @staticmethod
    def _maximum_energy(simulation) -> float:
        maximum = simulation.config.needs.maximum_energy

        return max(
            1.0,
            float(maximum),
        )

    @staticmethod
    def _maximum_hunger(simulation) -> float:
        maximum = simulation.config.needs.maximum_hunger

        return max(
            1.0,
            float(maximum),
        )