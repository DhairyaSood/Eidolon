from __future__ import annotations

import ctypes
import os

import pygame

from eidolon.rendering.agent_renderer import AgentRenderer
from eidolon.rendering.camera import Camera
from eidolon.rendering.overlays import OverlayRenderer
from eidolon.rendering.renderer import Renderer
from eidolon.rendering.theme import Fonts, THEME
from eidolon.rendering.world_renderer import WorldRenderer

from eidolon.interface.controls import Controls
from eidolon.interface.inspector import Inspector
from eidolon.interface.timeline import Timeline
from eidolon.interface.ui import UI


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
            "Eidolon — World Observatory"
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

        self.camera.fit_world(
            world,
            self.ui.world_rect,
            padding=18.0,
        )

        self.selected_agent_id: int | None = None

        self.paused = False
        self.speed = 1
        self.view_mode = "NORMAL"

        self.follow_selected = False

        self.dragging = False
        self.last_mouse_pos = (
            0,
            0,
        )

        self._pending_steps = 0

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
    ) -> None:
        self._last_simulation = simulation
        self._world = simulation.world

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

        if event.type == pygame.MOUSEBUTTONDOWN:
            self.last_mouse_pos = event.pos

            if event.button == 1:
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
                self._last_simulation.run_reproduction_pass()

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
            "EIDOLON",
            20,
            15,
            mono=False,
            size=20,
            color=self.theme.text,
            bold=True,
        )

        self.ui.draw_label(
            self.screen,
            "WORLD OBSERVATORY",
            122,
            21,
            mono=False,
            size=10,
            color=self.theme.text_secondary,
        )

        x = 370

        metrics = [
            (
                "SEED",
                str(self.seed)
                if self.seed is not None
                else "—",
            ),
            (
                "TICK",
                f"{simulation.clock.tick:,}",
            ),
            (
                "POPULATION",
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
                "SPEED",
                f"{self.speed}×",
            ),
            (
                "BIRTHS",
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
                15,
                mono=False,
                size=9,
                color=self.theme.text_muted,
                bold=True,
            )

            self.ui.draw_label(
                self.screen,
                value,
                x,
                34,
                mono=True,
                size=13,
                color=self.theme.text,
                bold=True,
            )

            x += 150

        state = (
            "PAUSED"
            if self.paused
            else "RUNNING"
        )

        state_color = (
            self.theme.warning
            if self.paused
            else self.theme.accent
        )

        self.ui.draw_right_label(
            self.screen,
            f"●  {state}",
            rect.right - 20,
            27,
            mono=False,
            size=11,
            color=state_color,
            bold=True,
        )

        pygame.draw.line(
            self.screen,
            self.theme.accent_dim,
            (
                20,
                rect.bottom - 2,
            ),
            (
                136,
                rect.bottom - 2,
            ),
            2,
        )

    # ------------------------------------------------------------------
    # World
    # ------------------------------------------------------------------

    def _render_world(
        self,
        simulation,
    ) -> None:
        rect = self.ui.world_rect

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
        )

        self.overlay_renderer.render_population_density(
            self.screen,
            simulation,
            self.camera,
            rect,
        )

        self.agent_renderer.render(
            self.screen,
            simulation,
            self.camera,
            rect,
            self.selected_agent_id,
        )

        self.overlay_renderer.draw_world_boundary(
            self.screen,
            simulation,
            self.camera,
            rect,
        )

        label = self.fonts.mono(
            10,
            bold=True,
        ).render(
            (
                f"WORLD  "
                f"{simulation.world.width}"
                f"×"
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

        mode_label = self.fonts.mono(
            10,
            bold=True,
        ).render(
            f"LAYER  {self.view_mode}",
            True,
            self.theme.text_secondary,
        )

        chip = pygame.Rect(
            rect.right
            - mode_label.get_width()
            - 27,
            rect.y + 10,
            mode_label.get_width() + 16,
            23,
        )

        pygame.draw.rect(
            self.screen,
            self.theme.panel,
            chip,
            border_radius=4,
        )

        pygame.draw.rect(
            self.screen,
            self.theme.border,
            chip,
            1,
            border_radius=4,
        )

        self.screen.blit(
            mode_label,
            (
                chip.x + 8,
                chip.y + 5,
            ),
        )

        newborn_count = _recent_birth_count(simulation)
        if newborn_count:
            birth_label = self.fonts.mono(
                10,
                bold=True,
            ).render(
                f"NEW CHILD ×{newborn_count}",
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