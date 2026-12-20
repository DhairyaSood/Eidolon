"""Tests for the event log system (A-05)."""

import json
import os
import sys
import tempfile

sys.path.insert(0, ".")

import pytest

from eidolon.core.events import Event, EventKind, EventLog
from eidolon.world.position import Position


def test_event_creation_and_fields():
    event = Event(
        tick=10,
        kind=EventKind.BIRTH,
        agent_ids=(1, 2),
        position=Position(5, 5),
        data={"generation": 1},
    )
    assert event.tick == 10
    assert event.kind == EventKind.BIRTH
    assert event.agent_ids == (1, 2)
    assert event.position == Position(5, 5)
    assert event.data == {"generation": 1}


def test_event_log_ring_buffer_drops_oldest():
    log = EventLog(max_size=3)
    for i in range(5):
        log.log(tick=i, kind=EventKind.BIRTH, agent_ids=(i,))

    assert len(log.events) == 3
    assert log.events[0].tick == 2
    assert log.events[-1].tick == 4


def test_event_log_count_and_get_events():
    log = EventLog(max_size=100)
    log.log(tick=1, kind=EventKind.BIRTH)
    log.log(tick=2, kind=EventKind.DEATH)
    log.log(tick=3, kind=EventKind.BIRTH)

    assert log.count(EventKind.BIRTH) == 2
    assert log.count(EventKind.DEATH) == 1

    births = log.get_events(kind=EventKind.BIRTH)
    assert len(births) == 2
    assert births[0].tick == 1
    assert births[1].tick == 3


def test_disk_sink_writes_json_lines():
    with tempfile.TemporaryDirectory() as tmpdir:
        sink_path = os.path.join(tmpdir, "events.jsonl")
        log = EventLog(max_size=100, sink_path=sink_path)

        log.log(tick=1, kind=EventKind.BIRTH, agent_ids=(1,), position=Position(2, 3))
        log.log(tick=2, kind=EventKind.DEATH, agent_ids=(1,), position=Position(2, 3))

        assert os.path.exists(sink_path)

        with open(sink_path, "r", encoding="utf-8") as f:
            lines = [json.loads(line) for line in f]

        assert len(lines) == 2
        assert lines[0]["kind"] == "birth"
        assert lines[0]["agent_ids"] == [1]
        assert lines[0]["position"] == {"x": 2, "y": 3}
        assert lines[1]["kind"] == "death"


def test_event_order_is_by_tick():
    log = EventLog()
    log.log(tick=10, kind=EventKind.BIRTH)
    log.log(tick=20, kind=EventKind.DEATH)

    events = log.get_events()
    assert events[0].tick < events[1].tick
