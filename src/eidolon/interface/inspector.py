from __future__ import annotations

import pygame

from eidolon.rendering.agent_renderer import (
    HUNGRY,
    JUVENILE,
    LOW_ENERGY,
    MATE_READY,
    classify_agent_statuses,
)
from eidolon.rendering.theme import Fonts, Theme
from eidolon.world.biome import Biome


class Inspector:
    """Agent and world observability panel."""

    SCROLL_STEP = 48

    def __init__(
        self,
        theme: Theme,
        fonts: Fonts,
    ) -> None:
        self.theme = theme
        self.fonts = fonts
        self.scroll_offset = 0
        self._max_scroll = 0
        self._content_key: int | None = None
        self._summary_key: tuple[int, int, int] | None = None
        self._summary: dict | None = None

    def scroll(self, amount: int) -> None:
        self.scroll_offset = max(
            0,
            min(
                self._max_scroll,
                self.scroll_offset - amount * self.SCROLL_STEP,
            ),
        )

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

        self._text(
            surface,
            "Field record",
            x,
            rect.y + 16,
            size=20,
            color=self.theme.text,
            font_kind="ui",
            bold=True,
        )

        pygame.draw.line(
            surface,
            self.theme.separator,
            (x, rect.y + 54),
            (right, rect.y + 54),
            1,
        )

        body_rect = pygame.Rect(
            rect.x + 1,
            rect.y + 62,
            rect.width - 2,
            rect.height - 122,
        )
        previous_clip = surface.get_clip()
        surface.set_clip(body_rect)

        content_key = (
            selected_agent.id
            if selected_agent is not None
            else None
        )
        if content_key != self._content_key:
            self.scroll_offset = 0
            self._content_key = content_key
        y = body_rect.y + 10 - self.scroll_offset

        if selected_agent is None:
            y = self._render_world_overview(
                surface,
                simulation,
                x,
                right,
                y,
            )

            self._update_scroll_limit(y, body_rect)
            surface.set_clip(previous_clip)
            self._footer(
                surface,
                rect,
                selected=False,
            )
            return

        self._text(
            surface,
            f"Agent  {selected_agent.id:06d}",
            x,
            y,
            size=16,
            color=self.theme.text,
            font_kind="mono",
            bold=True,
        )

        status = (
            "Alive"
            if selected_agent.alive
            else "Dead"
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

        y += 30

        pygame.draw.line(
            surface,
            self.theme.separator,
            (x, y),
            (right, y),
            1,
        )

        y += 14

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

        y = self._metric(
            surface,
            "AGE",
            str(selected_agent.age),
            x,
            y,
        )

        parent_ids = (
            ", ".join(str(value) for value in identity.parent_ids)
            if identity.parent_ids
            else "None"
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
            phenotype.sex.value.title(),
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
                else "Never"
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

        y = self._metric(
            surface,
            "REPRO DRIVE",
            f"{selected_agent.reproductive_drive:.2f}",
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

        y += 4

        # --------------------------------------------------------------
        # Habitat
        # --------------------------------------------------------------

        y = self._section(
            surface,
            "HABITAT",
            x,
            y,
        )

        tile = simulation.world.get_tile(selected_agent.position)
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
            "BIOME",
            tile.biome.name.title() if tile.biome is not None else "Unknown",
            x,
            y,
        )

        y = self._metric(
            surface,
            "ELEVATION",
            f"{tile.elevation:.2f}",
            x,
            y,
        )

        y = self._metric(
            surface,
            "TEMPERATURE",
            f"{tile.temperature:.2f}",
            x,
            y,
        )

        y = self._metric(
            surface,
            "MOISTURE",
            f"{tile.moisture:.2f}",
            x,
            y,
        )

        y = self._metric(
            surface,
            "LOCAL FOOD",
            f"{tile.food:.1f} / {tile.food_capacity:.1f}",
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
                "No recent path data",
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

        self._update_scroll_limit(y, body_rect)
        surface.set_clip(previous_clip)
        self._footer(
            surface,
            rect,
            selected=True,
        )

    def _render_world_overview(
        self,
        surface: pygame.Surface,
        simulation,
        x: int,
        right: int,
        y: int,
    ) -> int:
        self._text(
            surface,
            "Click a marker to inspect an agent",
            x,
            y,
            size=12,
            color=self.theme.text_secondary,
            font_kind="ui",
        )
        y += 22

        summary = self._world_summary(simulation)

        y = self._section(surface, "Demography", x, y)
        y = self._compact_metric(
            surface, "Dead agents", str(summary["dead"]), x, right, y
        )
        y = self._compact_metric(
            surface, "Low energy", str(summary["low_energy"]), x, right, y
        )
        y = self._compact_metric(
            surface, "Hungry", str(summary["hungry"]), x, right, y
        )
        y = self._compact_metric(
            surface, "Mate-ready", str(summary["mate_ready"]), x, right, y
        )
        y = self._compact_metric(
            surface, "Juveniles", str(summary["juveniles"]), x, right, y
        )
        y = self._compact_metric(
            surface, "Mean age", f'{summary["mean_age"]:.1f} ticks', x, right, y
        )
        y = self._compact_metric(
            surface, "Mean energy", f'{summary["mean_energy"]:.1f}', x, right, y
        )

        y = self._section(surface, "Environment", x, y)
        y = self._compact_metric(
            surface, "Mean elevation", f'{summary["elevation"]:.2f}', x, right, y
        )
        y = self._compact_metric(
            surface, "Mean temperature", f'{summary["temperature"]:.2f}', x, right, y
        )
        y = self._compact_metric(
            surface, "Mean moisture", f'{summary["moisture"]:.2f}', x, right, y
        )

        y = self._section(surface, "Biome coverage", x, y)
        total_tiles = simulation.world.width * simulation.world.height
        for biome in Biome:
            count = summary["biomes"][biome]
            y = self._biome_row(
                surface,
                biome.name.title(),
                count,
                total_tiles,
                x,
                right,
                y,
            )

        y = self._section(surface, "Resources", x, y)
        y = self._compact_metric(
            surface,
            "Food reserve",
            f'{summary["reserve"]:.1f}%',
            x,
            right,
            y,
        )
        y = self._compact_metric(
            surface,
            "Stored food",
            f'{summary["food"]:.1f}',
            x,
            right,
            y,
        )
        y = self._compact_metric(
            surface,
            "Food capacity",
            f'{summary["capacity"]:.1f}',
            x,
            right,
            y,
        )
        y = self._compact_metric(
            surface,
            "Mean growth / tick",
            f'{summary["growth"]:.3f}',
            x,
            right,
            y,
        )
        return y

    def _world_summary(self, simulation) -> dict:
        cache_key = (
            id(simulation),
            simulation.clock.tick,
            simulation.population_lifecycle.births,
        )
        if cache_key == self._summary_key and self._summary is not None:
            return self._summary

        alive = [agent for agent in simulation.agents if agent.alive]
        statuses = classify_agent_statuses(simulation)
        tile_count = simulation.world.width * simulation.world.height
        counts = {biome: 0 for biome in Biome}
        elevation = temperature = moisture = food = capacity = growth = 0.0
        for row in simulation.world.tiles:
            for tile in row:
                if tile.biome in counts:
                    counts[tile.biome] += 1
                elevation += tile.elevation
                temperature += tile.temperature
                moisture += tile.moisture
                food += max(0.0, tile.food)
                capacity += max(0.0, tile.food_capacity)
                growth += max(0.0, tile.food_growth_rate)

        summary = {
            "dead": len(simulation.agents) - len(alive),
            "low_energy": sum(
                LOW_ENERGY in statuses.get(agent.id, frozenset())
                for agent in alive
            ),
            "hungry": sum(
                HUNGRY in statuses.get(agent.id, frozenset())
                for agent in alive
            ),
            "mate_ready": sum(
                MATE_READY in statuses.get(agent.id, frozenset())
                for agent in alive
            ),
            "juveniles": sum(
                JUVENILE in statuses.get(agent.id, frozenset())
                for agent in alive
            ),
            "mean_age": (
                sum(agent.age or 0 for agent in alive) / len(alive)
                if alive
                else 0.0
            ),
            "mean_energy": (
                sum(agent.energy for agent in alive) / len(alive)
                if alive
                else 0.0
            ),
            "elevation": elevation / tile_count,
            "temperature": temperature / tile_count,
            "moisture": moisture / tile_count,
            "food": food,
            "capacity": capacity,
            "reserve": food / capacity * 100 if capacity else 0.0,
            "growth": growth / tile_count,
            "biomes": counts,
        }
        self._summary_key = cache_key
        self._summary = summary
        return summary

    def _compact_metric(
        self,
        surface: pygame.Surface,
        label: str,
        value: str,
        x: int,
        right: int,
        y: int,
    ) -> int:
        self._text(
            surface,
            label,
            x,
            y,
            size=12,
            color=self.theme.text_secondary,
            font_kind="ui",
        )
        self._text(
            surface,
            value,
            right,
            y,
            size=12,
            color=self.theme.text,
            font_kind="mono",
            right_aligned=True,
        )
        return y + 22

    def _biome_row(
        self,
        surface: pygame.Surface,
        label: str,
        count: int,
        total: int,
        x: int,
        right: int,
        y: int,
    ) -> int:
        ratio = count / total if total else 0.0
        self._text(
            surface,
            label,
            x,
            y,
            size=12,
            color=self.theme.text_secondary,
            font_kind="ui",
        )
        self._text(
            surface,
            f"{count:,}  {ratio * 100:.1f}%",
            right,
            y,
            size=11,
            color=self.theme.text,
            font_kind="mono",
            right_aligned=True,
        )
        track = pygame.Rect(x, y + 16, right - x, 3)
        pygame.draw.rect(surface, self.theme.panel_raised, track)
        if count:
            fill = pygame.Rect(
                track.x,
                track.y,
                max(1, round(track.width * ratio)),
                track.height,
            )
            pygame.draw.rect(surface, self.theme.accent_dim, fill)
        return y + 24

    def _update_scroll_limit(
        self,
        content_bottom: int,
        body_rect: pygame.Rect,
    ) -> None:
        self._max_scroll = max(
            0,
            content_bottom + self.scroll_offset - body_rect.bottom + 8,
        )
        self.scroll_offset = min(
            self.scroll_offset,
            self._max_scroll,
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
            text.capitalize(),
            x,
            y,
            size=12,
            color=self.theme.text_muted,
            font_kind="ui",
            bold=True,
        )

        return y + 24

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
            label.capitalize(),
            x,
            y,
            size=12,
            color=self.theme.text_secondary,
            font_kind="ui",
        )

        self._text(
            surface,
            value,
            x + 145,
            y,
            size=12,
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
            label.capitalize(),
            x,
            y,
            size=12,
            color=self.theme.text_secondary,
            font_kind="ui",
        )

        self._text(
            surface,
            value,
            x + 145,
            y,
            size=12,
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
        *,
        selected: bool,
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

        if selected:
            self._text(
                surface,
                "Click map to inspect another agent",
                x,
                y + 2,
                size=11,
                color=self.theme.text_muted,
                font_kind="ui",
            )

        hint = (
            "Wheel · more"
            if self._max_scroll
            else "F · follow"
            if selected
            else ""
        )
        if hint:
            self._text(
                surface,
                hint,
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