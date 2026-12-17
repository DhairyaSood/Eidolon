from collections import deque
from types import SimpleNamespace

import pygame

from eidolon.agents.agent_factory import AgentFactory
from eidolon.agents.identity import AgentIdentity
from eidolon.agents.phenotype import Phenotype
from eidolon.agents.sex import Sex
from eidolon.config import CONFIG
from eidolon.core.clock import SimulationClock
from eidolon.core.simulation import Simulation
from eidolon.interface.timeline import Timeline
from eidolon.main import (
    _capture_timeline_checkpoint,
    _restore_timeline,
)
from eidolon.rendering.theme import Fonts, THEME
from eidolon.rendering.pygame_renderer import PygameRenderer
from eidolon.world.position import Position
from eidolon.world.world import World


def test_timeline_scrubs_from_start_to_end_of_history() -> None:
    pygame.font.init()
    timeline = Timeline(THEME, Fonts())
    rect = pygame.Rect(10, 20, 1000, 74)
    rail_start = rect.x + 174
    rail_end = rect.right - 22
    rail_y = rect.y + 42

    assert timeline.begin_scrub(
        (rail_start, rail_y),
        rect,
        0,
        400,
    )
    assert timeline.preview_tick == 0
    assert timeline.update_scrub(
        (rail_end, rail_y),
        rect,
        0,
        400,
    ) == 400
    assert timeline.finish_scrub() == 400
    assert not timeline.is_scrubbing
    assert timeline.preview_tick is None


def test_timeline_ignores_clicks_outside_the_rail() -> None:
    pygame.font.init()
    timeline = Timeline(THEME, Fonts())
    rect = pygame.Rect(10, 20, 1000, 74)

    assert not timeline.begin_scrub(
        (rect.x + 120, rect.y + 10),
        rect,
        0,
        400,
    )
    assert timeline.finish_scrub() is None


def test_timeline_playhead_tracks_the_displayed_tick(monkeypatch) -> None:
    pygame.font.init()
    timeline = Timeline(THEME, Fonts())
    rect = pygame.Rect(10, 20, 1000, 74)
    surface = pygame.Surface(rect.size)
    drawn_lines = []
    draw_line = pygame.draw.line

    def track_line(target, color, start, end, width=1):
        drawn_lines.append((start, end, width))
        return draw_line(target, color, start, end, width)

    monkeypatch.setattr(pygame.draw, "line", track_line)
    timeline.render(
        surface,
        rect,
        tick=50,
        start_tick=0,
        end_tick=100,
    )

    marker = next(line for line in drawn_lines if line[2] == 2)
    expected_x = round((rect.x + 174 + rect.right - 22) / 2)
    assert marker[0][0] == expected_x
    assert marker[1][0] == expected_x


def test_renderer_routes_timeline_drag_to_a_seek_request() -> None:
    pygame.font.init()
    renderer = PygameRenderer.__new__(PygameRenderer)
    rect = pygame.Rect(10, 20, 1000, 74)
    renderer.timeline = Timeline(THEME, Fonts())
    renderer.ui = SimpleNamespace(rects={"timeline": rect})
    renderer._timeline_start_tick = 0
    renderer._timeline_end_tick = 120
    renderer._pending_timeline_seek = None
    renderer._pending_steps = 1
    renderer.paused = False
    renderer.last_mouse_pos = (0, 0)
    renderer.dragging = False
    renderer.display_layer_rects = {}

    rail_start = rect.x + 174
    rail_end = rect.right - 22
    rail_y = rect.y + 42
    renderer.handle_event(
        pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {"pos": (rail_start, rail_y), "button": 1},
        )
    )
    renderer.handle_event(
        pygame.event.Event(
            pygame.MOUSEMOTION,
            {"pos": (rail_end, rail_y)},
        )
    )
    renderer.handle_event(
        pygame.event.Event(
            pygame.MOUSEBUTTONUP,
            {"pos": (rail_end, rail_y), "button": 1},
        )
    )

    assert renderer.paused
    assert renderer._pending_steps == 0
    assert renderer.consume_pending_timeline_seek() == 120


def test_timeline_replays_to_the_requested_tick_deterministically() -> None:
    agents = [
        AgentFactory.create(
            identity=AgentIdentity(agent_id=1),
            position=Position(1, 1),
            phenotype=Phenotype(vision_radius=2, sex=Sex.FEMALE),
            config=CONFIG,
        ),
        AgentFactory.create(
            identity=AgentIdentity(agent_id=2),
            position=Position(3, 3),
            phenotype=Phenotype(vision_radius=2, sex=Sex.MALE),
            config=CONFIG,
        ),
    ]
    expected = Simulation(
        world=World(5, 5),
        agents=agents,
        clock=SimulationClock(),
        seed=123,
        config=CONFIG,
    )
    checkpoints = deque(
        [_capture_timeline_checkpoint(expected)],
        maxlen=6,
    )

    for _ in range(5):
        expected.step()
    checkpoints.append(_capture_timeline_checkpoint(expected))

    for _ in range(7):
        expected.step()

    assert _restore_timeline(checkpoints, 3, CONFIG).clock.tick == 3
    actual = _restore_timeline(checkpoints, 12, CONFIG)

    assert actual.clock.tick == expected.clock.tick
    assert [
        (
            agent.id,
            agent.position,
            agent.energy,
            agent.hunger,
            agent.age,
            tuple(agent.recent_positions),
        )
        for agent in actual.agents
    ] == [
        (
            agent.id,
            agent.position,
            agent.energy,
            agent.hunger,
            agent.age,
            tuple(agent.recent_positions),
        )
        for agent in expected.agents
    ]
    assert actual.random.getstate() == expected.random.getstate()
    assert actual.reproduction_rng.getstate() == expected.reproduction_rng.getstate()
    assert actual.mutation_rng.getstate() == expected.mutation_rng.getstate()
    assert actual.mortality_rng.getstate() == expected.mortality_rng.getstate()
