from __future__ import annotations

import time
from collections.abc import Iterable
import ctypes
import os

import pygame

from eidolon.config import EidolonConfig
from eidolon.interface.controls import Controls
from eidolon.interface.inspector import Inspector
from eidolon.interface.timeline import Timeline
from eidolon.interface.ui import UI
from eidolon.rendering.agent_renderer import (
    HUNGRY,
    JUVENILE,
    LOW_ENERGY,
    MATE_READY,
    AgentRenderer,
    classify_agent_statuses,
)
from eidolon.rendering.camera import Camera
from eidolon.rendering.overlays import OverlayRenderer
from eidolon.rendering.renderer import Renderer
from eidolon.rendering.theme import THEME, Fonts
from eidolon.rendering.world_renderer import WorldRenderer
from eidolon.world.biome import Biome


def _recent_birth_count(simulation) -> int:
    first_recent_tick = max(
        0,
        simulation.clock.tick - 1,
    )
    return sum(
        1
        for agent in simulation.agents
        if agent.alive
        and agent.identity is not None
        and agent.identity.generation > 0
        and first_recent_tick
        <= agent.identity.birth_tick
        <= simulation.clock.tick
    )


def _enable_windows_dpi_awareness() -> None:
    """Prevent Windows from blurring the Pygame surface."""

    if os.name != "nt":
        return

    try:
        ctypes.windll.user32.SetProcessDpiAwarenessContext(
            ctypes.c_void_p(-4)
        )
        return
    except (AttributeError, OSError):
        pass

    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass


class PygameRenderer(Renderer):
    """Eidolon desktop visualization shell."""

    VIEW_MODES = (
        "NORMAL",
        "ELEVATION",
        "TEMPERATURE",
        "MOISTURE",
        "FOOD",
        "ASCII",
    )

    MIN_WIDTH = 1180
    MIN_HEIGHT = 700

    MAX_WIDTH = 1920
    MAX_HEIGHT = 1080

    SCREEN_MARGIN_X = 80
    SCREEN_MARGIN_Y = 100

    def __init__(
        self,
        world,
        seed: int | None = None,
    ) -> None:
        _enable_windows_dpi_awareness()

        os.environ.setdefault(
            "SDL_VIDEO_CENTERED",
            "1",
        )

        pygame.init()

        display_info = pygame.display.Info()

        width = min(
            self.MAX_WIDTH,
            max(
                self.MIN_WIDTH,
                display_info.current_w
                - self.SCREEN_MARGIN_X,
            ),
        )

        height = min(
            self.MAX_HEIGHT,
            max(
                self.MIN_HEIGHT,
                display_info.current_h
                - self.SCREEN_MARGIN_Y,
            ),
        )

        self.screen = pygame.display.set_mode(
            (
                width,
                height,
            ),
            pygame.RESIZABLE,
        )

        pygame.display.set_caption(
            "Eidolon — Field Observatory"
        )

        self.clock = pygame.time.Clock()

        self.theme = THEME
        self.fonts = Fonts()

        self.ui = UI(
            width,
            height,
            self.theme,
        )

        self.camera = Camera()

        self.world_renderer = WorldRenderer(
            self.theme,
            self.fonts,
        )

        self.agent_renderer = AgentRenderer(
            self.theme,
        )

        self.overlay_renderer = OverlayRenderer(
            self.theme,
        )

        self.inspector = Inspector(
            self.theme,
            self.fonts,
        )

        self.controls = Controls(
            self.theme,
            self.fonts,
        )

        self.timeline = Timeline(
            self.theme,
            self.fonts,
        )

        self._world = world
        self._last_simulation = None
        self.seed = seed
        self._timeline_start_tick = 0
        self._timeline_end_tick = 0
        self._pending_timeline_seek: int | None = None
        self._timeline_history_changed = False

        self.camera.fit_world(
            world,
            self.ui.world_rect,
            padding=18.0,
        )

        self.selected_agent_id: int | None = None

        self.paused = False
        self.speed = 1
        self.view_mode = "NORMAL"
        self._view_mode_before_ascii = "NORMAL"
        self.display_layers = {
            "terrain": True,
            "resources": True,
            "agents": True,
            LOW_ENERGY: False,
            HUNGRY: False,
            MATE_READY: False,
            JUVENILE: False,
        }
        self.display_layer_rects: dict[str, pygame.Rect] = {}
        self._last_birth_pass_feedback: str | None = None

        self.follow_selected = False

        self.dragging = False
        self.last_mouse_pos = (
            0,
            0,
        )

        self._pending_steps = 0

        # Performance metrics (FPS and TPS counters)
        self._frame_times: list[float] = []
        self._last_frame_time = time.perf_counter()
        self._tps = 0.0
        self._last_tick_count = 0

    def update_performance_metrics(self, tick: int) -> None:
        """Update performance metrics for FPS/TPS display."""
        self._last_tick_count = tick
        current_time = time.perf_counter()
        elapsed = current_time - self._last_frame_time
        self._last_frame_time = current_time
        if len(self._frame_times) >= 100:
            self._frame_times.pop(0)
        self._frame_times.append(elapsed)
        if elapsed > 0:
            self._tps = (tick - self._last_tick_count) / elapsed

    def get_fps(self) -> float:
        """Return the current frames per second."""
        if not self._frame_times:
            return 0.0
        return 1.0 / (sum(self._frame_times) / len(self._frame_times))

    def get_tps(self) -> float:
        """Return the current ticks per second."""
        return self._tps

    @property
    def selected_agent(self):
        if (
            self.selected_agent_id is None
            or self._last_simulation is None
        ):
            return None

        return next(
            (
                agent
                for agent
                in self._last_simulation.agents
                if agent.id
                == self.selected_agent_id
            ),
            None,
        )

    # ------------------------------------------------------------------
    # Render
    # ------------------------------------------------------------------

    def render(
        self,
        simulation,
        timeline_start_tick: int = 0,
        timeline_end_tick: int | None = None,
    ) -> None:
        self._last_simulation = simulation
        self._world = simulation.world
        self._timeline_start_tick = min(
            timeline_start_tick,
            simulation.clock.tick,
        )
        self._timeline_end_tick = max(
            simulation.clock.tick,
            timeline_end_tick
            if timeline_end_tick is not None
            else simulation.clock.tick,
        )

        if self.follow_selected:
            self._maybe_follow_selected()

        self.camera.clamp_to_world(
            simulation.world,
            self.ui.world_rect,
        )

        self.screen.fill(
            self.theme.background
        )

        self._render_top_bar(
            simulation
        )

        self._render_display_layers(
            self.ui.rects["layers"]
        )

        self._render_world(
            simulation
        )

        self._render_right_panel(
            simulation
        )

        self.timeline.render(
            self.screen,
            self.ui.rects["timeline"],
            simulation.clock.tick,
            self._timeline_start_tick,
            self._timeline_end_tick,
        )

        self.controls.render(
            self.screen,
            self.ui.rects["controls"],
            paused=self.paused,
            speed=self.speed,
            view_mode=self.view_mode,
            zoom=self.camera.zoom,
        )

        pygame.display.flip()

        # Update performance metrics and display FPS/TPS counter
        self.update_performance_metrics(simulation.clock.tick)
        self._render_performance_stats()

    def _render_performance_stats(self) -> None:
        """Render FPS and TPS counter at the top-right corner."""
        fps = self.get_fps()
        tps = self.get_tps()

        # Create a surface for the stats counter
        stats_text = f"FPS: {fps:.1f}  TPS: {tps:.1f}"
        font = self.fonts.mono(10)
        text_surface = font.render(stats_text, True, self.theme.text)

        # Position at top-right with padding
        stats_rect = text_surface.get_rect(
            topright=(self.ui.world_rect.right - 10, 20)
        )
        self.screen.blit(text_surface, stats_rect)

    # ------------------------------------------------------------------
    # Input
    # ------------------------------------------------------------------

    def handle_event(
        self,
        event: pygame.event.Event,
    ) -> None:
        if event.type == pygame.VIDEORESIZE:
            self.ui.resize(
                event.w,
                event.h,
            )

            if self._last_simulation is None:
                self.camera.fit_world(
                    self._world,
                    self.ui.world_rect,
                    padding=18.0,
                )
            else:
                self.camera.clamp_to_world(
                    self._world,
                    self.ui.world_rect,
                )

            return

        if event.type == pygame.MOUSEWHEEL:
            position = getattr(event, "pos", None)
            if position is None:
                position = pygame.mouse.get_pos()
            if self.ui.inspector_rect.collidepoint(position):
                self.inspector.scroll(event.y)
            return

        if event.type == pygame.MOUSEBUTTONDOWN:
            self.last_mouse_pos = event.pos

            if event.button == 1:
                if self._toggle_display_layer(event.pos):
                    return

                if self.timeline.begin_scrub(
                    event.pos,
                    self.ui.rects["timeline"],
                    self._timeline_start_tick,
                    self._timeline_end_tick,
                ):
                    self.paused = True
                    self._pending_steps = 0
                    return

                command = (
                    self.controls.handle_mouse(
                        event.pos
                    )
                )

                if command is not None:
                    self._apply_control(
                        command
                    )
                    return

                if self.ui.world_rect.collidepoint(
                    event.pos
                ):
                    self._select_at(
                        event.pos
                    )

            elif event.button == 2:
                self.dragging = True

            elif (
                event.button == 4
                and self.ui.world_rect.collidepoint(
                    event.pos
                )
            ):
                self.camera.zoom_at(
                    1.12,
                    event.pos,
                    self.ui.world_rect,
                )

            elif (
                event.button == 5
                and self.ui.world_rect.collidepoint(
                    event.pos
                )
            ):
                self.camera.zoom_at(
                    1.0 / 1.12,
                    event.pos,
                    self.ui.world_rect,
                )

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 2:
                self.dragging = False
            elif event.button == 1 and self.timeline.is_scrubbing:
                self.timeline.update_scrub(
                    event.pos,
                    self.ui.rects["timeline"],
                    self._timeline_start_tick,
                    self._timeline_end_tick,
                )
                self._pending_timeline_seek = (
                    self.timeline.finish_scrub()
                )

        elif (
            event.type == pygame.MOUSEMOTION
            and self.timeline.is_scrubbing
        ):
            self.timeline.update_scrub(
                event.pos,
                self.ui.rects["timeline"],
                self._timeline_start_tick,
                self._timeline_end_tick,
            )

        elif (
            event.type == pygame.MOUSEMOTION
            and self.dragging
        ):
            dx = (
                event.pos[0]
                - self.last_mouse_pos[0]
            )

            dy = (
                event.pos[1]
                - self.last_mouse_pos[1]
            )

            self.camera.pan_pixels(
                dx,
                dy,
            )

            self.last_mouse_pos = event.pos

        elif event.type == pygame.KEYDOWN:
            self._handle_key(
                event.key
            )

    def _handle_key(
        self,
        key: int,
    ) -> None:
        if key == pygame.K_SPACE:
            self.paused = not self.paused

        elif key == pygame.K_1:
            self.speed = 1

        elif key == pygame.K_2:
            self.speed = 10

        elif key == pygame.K_3:
            self.speed = 100

        elif key in (
            pygame.K_EQUALS,
            pygame.K_PLUS,
            pygame.K_KP_PLUS,
        ):
            self._zoom_camera(1.2)

        elif key in (
            pygame.K_MINUS,
            pygame.K_KP_MINUS,
        ):
            self._zoom_camera(1.0 / 1.2)

        elif (
            key == pygame.K_f
            and self.selected_agent is not None
        ):
            self.follow_selected = (
                not self.follow_selected
            )

            if self.follow_selected:
                self.camera.focus_on(
                    self.selected_agent.position,
                    self._world,
                    self.ui.world_rect,
                )

        elif key == pygame.K_ESCAPE:
            self.selected_agent_id = None
            self.follow_selected = False

        elif key == pygame.K_0:
            self.view_mode = "NORMAL"

        elif key == pygame.K_e:
            self.view_mode = "ELEVATION"

        elif key == pygame.K_t:
            self.view_mode = "TEMPERATURE"

        elif key == pygame.K_m:
            self.view_mode = "MOISTURE"

        elif key == pygame.K_r:
            self.view_mode = "FOOD"

        elif key == pygame.K_a:
            self._apply_control("ascii")

        elif key == pygame.K_l:
            self._apply_control("layer")

        elif key == pygame.K_c:
            self.camera.fit_world(
                self._world,
                self.ui.world_rect,
                padding=18.0,
            )

    # ------------------------------------------------------------------
    # Controls
    # ------------------------------------------------------------------

    def _apply_control(
        self,
        command: str,
    ) -> None:
        if command == "toggle":
            self.paused = not self.paused

        elif command.startswith(
            "speed:"
        ):
            self.speed = int(
                command.split(
                    ":",
                    1,
                )[1]
            )

        elif command == "step":
            self.paused = True
            self._pending_steps += 1

        elif command == "fit":
            self.follow_selected = False

            self.camera.fit_world(
                self._world,
                self.ui.world_rect,
                padding=18.0,
            )

        elif command == "zoom-in":
            self._zoom_camera(1.2)

        elif command == "zoom-out":
            self._zoom_camera(1.0 / 1.2)

        elif command == "center":
            if self.selected_agent is not None:
                self.follow_selected = False

                self.camera.focus_on(
                    self.selected_agent.position,
                    self._world,
                    self.ui.world_rect,
                )
            else:
                self.follow_selected = False

                self.camera.center_on_world(
                    self._world
                )

        elif command == "birth-pass":
            if self._last_simulation is not None:
                self.paused = True
                result = self._last_simulation.run_reproduction_pass()
                pair_word = "pair" if result.attempted_pairs == 1 else "pairs"
                birth_word = (
                    "birth"
                    if result.successful_births == 1
                    else "births"
                )
                mutation_word = (
                    "mutation"
                    if result.mutation_events == 1
                    else "mutations"
                )
                self._last_birth_pass_feedback = (
                    f"Last pass: {result.attempted_pairs} {pair_word}, "
                    f"{result.successful_births} {birth_word}, "
                    f"{result.mutation_events} {mutation_word}"
                )
                self._timeline_history_changed = True

        elif command == "ascii":
            if self.view_mode == "ASCII":
                previous_mode = getattr(
                    self,
                    "_view_mode_before_ascii",
                    "NORMAL",
                )
                self.view_mode = (
                    previous_mode
                    if previous_mode != "ASCII"
                    else "NORMAL"
                )
            else:
                self._view_mode_before_ascii = self.view_mode
                self.view_mode = "ASCII"

        elif command == "layer":
            index = self.VIEW_MODES.index(self.view_mode)
            next_mode = self.VIEW_MODES[
                (index + 1) % len(self.VIEW_MODES)
            ]
            if next_mode == "ASCII":
                self._view_mode_before_ascii = self.view_mode
            self.view_mode = next_mode

    def _toggle_display_layer(self, position: tuple[int, int]) -> bool:
        for layer, rect in self.display_layer_rects.items():
            if rect.collidepoint(position):
                self.display_layers[layer] = not self.display_layers[layer]
                return True
        return False

    def consume_pending_timeline_seek(self) -> int | None:
        target_tick = self._pending_timeline_seek
        self._pending_timeline_seek = None
        return target_tick

    def consume_timeline_history_change(self) -> bool:
        history_changed = self._timeline_history_changed
        self._timeline_history_changed = False
        return history_changed

    def _zoom_camera(
        self,
        factor: float,
    ) -> None:
        self.camera.zoom_at(
            factor,
            self.ui.world_rect.center,
            self.ui.world_rect,
        )
        self.camera.clamp_to_world(
            self._world,
            self.ui.world_rect,
        )

    def consume_pending_steps(
        self,
    ) -> int:
        pending = self._pending_steps

        self._pending_steps = 0

        return pending

    def should_step(self) -> bool:
        return not self.paused

    def steps_per_frame(self) -> int:
        return self.speed

    # ------------------------------------------------------------------
    # Selection
    # ------------------------------------------------------------------

    def _select_at(
        self,
        screen_position: tuple[int, int],
    ) -> None:
        if self._last_simulation is None:
            return

        world_x, world_y = (
            self.camera.screen_to_world(
                screen_position[0],
                screen_position[1],
                self.ui.world_rect,
            )
        )

        candidate = (
            self.agent_renderer.nearest_agent(
                self._last_simulation,
                world_x,
                world_y,
                max(
                    0.45,
                    0.8
                    / self.camera.zoom,
                ),
            )
        )

        if candidate is None:
            self.selected_agent_id = None
            self.follow_selected = False
            return

        self.selected_agent_id = candidate.id

    def _maybe_follow_selected(self) -> None:
        if self.selected_agent is not None:
            self.camera.center_on(
                self.selected_agent.position
            )

    # ------------------------------------------------------------------
    # Top bar
    # ------------------------------------------------------------------

    def _render_top_bar(
        self,
        simulation,
    ) -> None:
        rect = self.ui.rects["top"]

        pygame.draw.rect(
            self.screen,
            self.theme.panel_secondary,
            rect,
        )

        pygame.draw.line(
            self.screen,
            self.theme.border,
            rect.bottomleft,
            rect.bottomright,
            1,
        )

        self.ui.draw_label(
            self.screen,
            "Eidolon",
            20,
            16,
            mono=False,
            size=21,
            color=self.theme.text,
        )

        self.ui.draw_label(
            self.screen,
            "Field station",
            105,
            24,
            mono=False,
            size=12,
            color=self.theme.text_secondary,
        )

        x = 320

        metrics = [
            (
                "Seed",
                str(self.seed)
                if self.seed is not None
                else "—",
            ),
            (
                "Tick",
                f"{simulation.clock.tick:,}",
            ),
            (
                "Population",
                str(
                    sum(
                        1
                        for agent
                        in simulation.agents
                        if agent.alive
                    )
                ),
            ),
            (
                "Total births",
                str(
                    simulation.population_lifecycle.births
                ),
            ),
        ]

        for label, value in metrics:
            self.ui.draw_label(
                self.screen,
                label,
                x,
                10,
                mono=False,
                size=10,
                color=self.theme.text_muted,
            )

            self.ui.draw_label(
                self.screen,
                value,
                x,
                28,
                mono=True,
                size=14,
                color=self.theme.text,
            )

            x += 160

        state = (
            "Paused"
            if self.paused
            else "Running"
        )

        state_color = (
            self.theme.warning
            if self.paused
            else self.theme.accent
        )

        state_surface = self.fonts.ui(12, bold=True).render(
            state,
            True,
            state_color,
        )
        state_rect = state_surface.get_rect(
            midright=(rect.right - 20, rect.centery),
        )
        pygame.draw.circle(
            self.screen,
            state_color,
            (state_rect.left - 10, rect.centery),
            3,
        )
        self.screen.blit(state_surface, state_rect)
        if self._last_birth_pass_feedback is not None:
            feedback = self.fonts.mono(9).render(
                self._last_birth_pass_feedback,
                True,
                self.theme.text_muted,
            )
            self.screen.blit(
                feedback,
                feedback.get_rect(
                    bottomright=(rect.right - 20, rect.bottom - 4),
                ),
            )

    # ------------------------------------------------------------------
    # World
    # ------------------------------------------------------------------

    def _render_world(
        self,
        simulation,
    ) -> None:
        rect = self.ui.world_rect
        highlighted_statuses = frozenset(
            status
            for status in (LOW_ENERGY, HUNGRY, MATE_READY, JUVENILE)
            if self.display_layers[status]
        )
        agent_statuses = (
            classify_agent_statuses(simulation)
            if highlighted_statuses
            else {}
        )
        visible_agents = [
            agent
            for agent in simulation.agents
            if agent.alive
            and (
                self.display_layers["agents"]
                or agent_statuses.get(agent.id, frozenset())
                & highlighted_statuses
            )
        ]

        pygame.draw.rect(
            self.screen,
            self.theme.panel_secondary,
            rect,
        )

        self.world_renderer.render(
            self.screen,
            simulation.world,
            self.camera,
            rect,
            self.view_mode,
            agents=visible_agents,
            selected_agent_id=self.selected_agent_id,
            show_terrain=self.display_layers["terrain"],
            show_resources=self.display_layers["resources"],
            agent_statuses=agent_statuses,
            highlighted_statuses=highlighted_statuses,
        )

        if self.view_mode == "ASCII":
            self._render_ascii_legend(rect)
        else:
            if self.display_layers["agents"]:
                self.overlay_renderer.render_population_density(
                    self.screen,
                    simulation,
                    self.camera,
                    rect,
                )

            if self.display_layers["agents"] or highlighted_statuses:
                self.agent_renderer.render(
                    self.screen,
                    simulation,
                    self.camera,
                    rect,
                    self.selected_agent_id,
                    agent_statuses=agent_statuses,
                    show_agents=self.display_layers["agents"],
                    highlighted_statuses=highlighted_statuses,
                )

        self.overlay_renderer.draw_world_boundary(
            self.screen,
            simulation,
            self.camera,
            rect,
        )

        self._render_map_scale(simulation, rect)
        if self.view_mode != "ASCII":
            self._render_map_coordinates(simulation, rect)

        label = self.fonts.mono(
            11,
        ).render(
            (
                f"World  "
                f"{simulation.world.width}"
                f" × "
                f"{simulation.world.height}"
            ),
            True,
            self.theme.text_secondary,
        )

        self.screen.blit(
            label,
            (
                rect.x + 14,
                rect.y + 13,
            ),
        )

        newborn_count = _recent_birth_count(simulation)
        if newborn_count:
            birth_label = self.fonts.mono(
                11,
            ).render(
                f"New this tick  {newborn_count}",
                True,
                self.theme.accent,
            )
            birth_chip = pygame.Rect(
                rect.x + 14,
                rect.bottom - 38,
                birth_label.get_width() + 20,
                26,
            )
            pygame.draw.rect(
                self.screen,
                self.theme.panel,
                birth_chip,
                border_radius=4,
            )
            pygame.draw.rect(
                self.screen,
                self.theme.accent_dim,
                birth_chip,
                1,
                border_radius=4,
            )
            self.screen.blit(
                birth_label,
                birth_label.get_rect(
                    center=birth_chip.center,
                ),
            )

    def _render_ascii_legend(self, rect: pygame.Rect) -> None:
        entries = [
            (
                self.world_renderer._ASCII_GLYPHS[biome],
                biome.name.title(),
                self.world_renderer._ASCII_COLORS[biome],
            )
            for biome in Biome
        ]
        entries.extend(
            (
                ("*", "Flora", self.theme.text_secondary),
                ("+", "Food", self.theme.warning),
                ("@", "Agent", self.theme.accent),
                ("&", "Crowd", self.theme.accent),
                ("X", "Selected", self.theme.text),
                ("!", "Low energy", self.theme.danger),
                ("h", "Hungry", self.theme.warning),
                ("R", "Mate-ready", self.theme.info),
                ("j", "Juvenile", self.theme.accent),
            )
        )
        font = self.fonts.mono(12)
        world_left = self.camera.world_to_screen(0, 0, rect)[0]
        world_right = self.camera.world_to_screen(
            self._world.width,
            self._world.height,
            rect,
        )[0]
        glyph_width = font.size("M")[0]
        name_width = max(font.size(name)[0] for _, name, _ in entries)
        column_width = glyph_width + 8 + name_width
        vertical_width = column_width + 24
        rows = len(entries)
        columns = 1
        left_gutter = world_left - rect.left
        right_gutter = rect.right - world_right
        if left_gutter >= vertical_width + 12:
            x = rect.left + 10
            y = rect.top + 42
        elif right_gutter >= vertical_width + 12:
            x = world_right + 8
            y = rect.top + 42
        else:
            columns = 2
            rows = (len(entries) + 1) // 2
            x = rect.right - (column_width * 2 + 48) - 12
            y = rect.top + 12

        legend_rect = pygame.Rect(
            x,
            y,
            column_width * columns + 24 + (12 if columns == 2 else 0),
            32 + rows * 18,
        )
        pygame.draw.rect(
            self.screen,
            self.theme.panel,
            legend_rect,
            border_radius=4,
        )
        pygame.draw.rect(
            self.screen,
            self.theme.border,
            legend_rect,
            1,
            border_radius=4,
        )
        self.ui.draw_label(
            self.screen,
            "Legend",
            legend_rect.x + 12,
            legend_rect.y + 7,
            size=12,
            color=self.theme.text_secondary,
        )
        if columns == 2:
            pygame.draw.line(
                self.screen,
                self.theme.separator,
                (legend_rect.centerx, legend_rect.y + 26),
                (legend_rect.centerx, legend_rect.bottom - 8),
                1,
            )

        for index, (glyph, name, color) in enumerate(entries):
            column = index // rows
            row = index % rows
            entry_x = (
                legend_rect.x
                + 12
                + column * (column_width + 12)
            )
            entry_y = legend_rect.y + 27 + row * 18
            self.screen.blit(
                font.render(glyph, True, color),
                (entry_x, entry_y),
            )
            self.screen.blit(
                font.render(name, True, self.theme.text_secondary),
                (entry_x + glyph_width + 8, entry_y),
            )

    def _render_display_layers(self, rect: pygame.Rect) -> None:
        options = (
            ("terrain", "Terrain", self.theme.accent),
            ("resources", "Resources", self.theme.warning),
            ("agents", "Agents", self.theme.accent),
            (LOW_ENERGY, "Low energy", self.theme.danger),
            (HUNGRY, "Hungry", self.theme.warning),
            (MATE_READY, "Mate-ready", self.theme.info),
            (JUVENILE, "Juvenile", self.theme.accent),
        )
        font = self.fonts.ui(11)
        pygame.draw.rect(
            self.screen,
            self.theme.panel_secondary,
            rect,
        )
        pygame.draw.line(
            self.screen,
            self.theme.border,
            rect.bottomleft,
            rect.bottomright,
            1,
        )
        self.ui.draw_label(
            self.screen,
            "Map layers",
            rect.x + 12,
            rect.centery - 7,
            size=11,
            color=self.theme.text_secondary,
        )

        self.display_layer_rects.clear()
        cursor_x = rect.x + 106
        row_y = rect.centery - 9
        for key, label, color in options:
            item_width = 12 + 6 + font.size(label)[0] + 16
            item_rect = pygame.Rect(
                cursor_x,
                row_y,
                item_width - 4,
                18,
            )
            self.display_layer_rects[key] = item_rect
            checkbox = pygame.Rect(
                item_rect.x,
                item_rect.y + 3,
                12,
                12,
            )
            checked = self.display_layers[key]
            pygame.draw.rect(
                self.screen,
                self.theme.panel_raised,
                checkbox,
                border_radius=2,
            )
            pygame.draw.rect(
                self.screen,
                color if checked else self.theme.border_strong,
                checkbox,
                1,
                border_radius=2,
            )
            if checked:
                pygame.draw.line(
                    self.screen,
                    color,
                    (checkbox.x + 3, checkbox.y + 6),
                    (checkbox.x + 5, checkbox.y + 9),
                    2,
                )
                pygame.draw.line(
                    self.screen,
                    color,
                    (checkbox.x + 5, checkbox.y + 9),
                    (checkbox.x + 10, checkbox.y + 3),
                    2,
                )
            self.ui.draw_label(
                self.screen,
                label,
                checkbox.right + 6,
                item_rect.y + 1,
                size=11,
                color=(
                    self.theme.text
                    if checked
                    else self.theme.text_secondary
                ),
            )
            cursor_x += item_width

    def _render_map_coordinates(
        self,
        simulation,
        rect: pygame.Rect,
    ) -> None:
        top_left = self.camera.world_to_screen(
            0,
            0,
            rect,
        )
        bottom_right = self.camera.world_to_screen(
            simulation.world.width,
            simulation.world.height,
            rect,
        )
        if (
            top_left[0] < rect.left
            or top_left[1] < rect.top + 14
            or bottom_right[0] > rect.right
            or bottom_right[1] > rect.bottom
        ):
            return

        font = self.fonts.mono(9)
        for index in range(5):
            ratio = index / 4
            x = round(top_left[0] + (bottom_right[0] - top_left[0]) * ratio)
            y = round(top_left[1] + (bottom_right[1] - top_left[1]) * ratio)
            x_label = font.render(
                f"{round(simulation.world.width * ratio)}",
                True,
                self.theme.text_muted,
            )
            y_label = font.render(
                f"{round(simulation.world.height * ratio)}",
                True,
                self.theme.text_muted,
            )
            pygame.draw.line(
                self.screen,
                self.theme.border_strong,
                (x, top_left[1]),
                (x, top_left[1] + 4),
                1,
            )
            pygame.draw.line(
                self.screen,
                self.theme.border_strong,
                (top_left[0] - 4, y),
                (top_left[0], y),
                1,
            )
            self.screen.blit(
                x_label,
                x_label.get_rect(midtop=(x, top_left[1] - 14)),
            )
            self.screen.blit(
                y_label,
                y_label.get_rect(midright=(top_left[0] - 7, y)),
            )

    def _render_map_scale(
        self,
        simulation,
        rect: pygame.Rect,
    ) -> None:
        world_right = self.camera.world_to_screen(
            simulation.world.width,
            simulation.world.height,
            rect,
        )[0]
        gutter = rect.right - world_right
        if gutter < 140:
            return

        x = world_right + 22
        north_y = rect.y + 82
        self.ui.draw_centered_label(
            self.screen,
            "N",
            pygame.Rect(x, north_y - 20, 20, 16),
            mono=True,
            size=11,
            color=self.theme.text_secondary,
        )
        pygame.draw.line(
            self.screen,
            self.theme.text_muted,
            (x + 10, north_y + 18),
            (x + 10, north_y),
            1,
        )
        pygame.draw.line(
            self.screen,
            self.theme.text_muted,
            (x + 10, north_y),
            (x + 6, north_y + 6),
            1,
        )
        pygame.draw.line(
            self.screen,
            self.theme.text_muted,
            (x + 10, north_y),
            (x + 14, north_y + 6),
            1,
        )

        scale_tiles = min(
            10,
            max(1, int((gutter - 44) / self.camera.zoom)),
        )
        scale_width = round(scale_tiles * self.camera.zoom)
        scale_y = rect.centery + 26
        pygame.draw.line(
            self.screen,
            self.theme.text_secondary,
            (x, scale_y),
            (x + scale_width, scale_y),
            1,
        )
        for marker_x in (x, x + scale_width):
            pygame.draw.line(
                self.screen,
                self.theme.text_secondary,
                (marker_x, scale_y - 4),
                (marker_x, scale_y + 4),
                1,
            )
        scale_label = self.fonts.mono(10).render(
            f"{scale_tiles} tiles",
            True,
            self.theme.text_muted,
        )
        self.screen.blit(
            scale_label,
            scale_label.get_rect(topleft=(x, scale_y + 8)),
        )

    def _render_right_panel(
        self,
        simulation,
    ) -> None:
        self.inspector.render(
            self.screen,
            self.ui.inspector_rect,
            simulation,
            self.selected_agent,
        )

    def shutdown(self) -> None:
        pygame.quit()