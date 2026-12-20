"""Typed history of simulation events in a ring buffer with optional disk sink."""

from __future__ import annotations

import json
from collections import deque
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

from eidolon.world.position import Position


class EventKind(Enum):
    BIRTH = "birth"
    DEATH = "death"
    STARVATION = "starvation"
    CONCEPTION_ATTEMPT = "conception_attempt"
    FLORA_SPREAD_BATCH = "flora_spread_batch"


@dataclass(frozen=True, slots=True)
class Event:
    tick: int
    kind: EventKind
    agent_ids: tuple[int, ...] = ()
    position: Position | None = None
    data: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "tick": self.tick,
            "kind": self.kind.value,
            "agent_ids": list(self.agent_ids),
            "position": {"x": self.position.x, "y": self.position.y} if self.position else None,
            "data": self.data,
        }


class EventLog:
    """Ring buffer for simulation events with optional disk sink."""

    def __init__(self, max_size: int = 50000, sink_path: str | Path | None = None):
        self.max_size = max_size
        self.events: deque[Event] = deque(maxlen=max_size)
        self.sink_path = Path(sink_path) if sink_path else None
        if self.sink_path:
            self.sink_path.parent.mkdir(parents=True, exist_ok=True)

    def append(self, event: Event) -> None:
        self.events.append(event)
        if self.sink_path:
            with open(self.sink_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(event.to_dict()) + "\n")

    def log(
        self,
        tick: int,
        kind: EventKind,
        agent_ids: tuple[int, ...] = (),
        position: Position | None = None,
        data: dict[str, Any] | None = None,
    ) -> Event:
        event = Event(
            tick=tick,
            kind=kind,
            agent_ids=agent_ids,
            position=position,
            data=data or {},
        )
        self.append(event)
        return event

    def get_events(
        self,
        kind: EventKind | None = None,
        min_tick: int | None = None,
        max_tick: int | None = None,
    ) -> list[Event]:
        result = []
        for event in self.events:
            if kind is not None and event.kind != kind:
                continue
            if min_tick is not None and event.tick < min_tick:
                continue
            if max_tick is not None and event.tick > max_tick:
                continue
            result.append(event)
        return result

    def count(self, kind: EventKind) -> int:
        return sum(1 for e in self.events if e.kind == kind)
