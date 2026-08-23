from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

from eidolon.config import CONFIG, EidolonConfig
from eidolon.world.position import Position


@dataclass
class Agent:
    """Current agent state."""

    id: int
    position: Position
    energy: float | None = None
    hunger: float | None = None
    age: int | None = None
    vision_radius: int | None = None
    recent_positions: deque[Position] | None = None
    alive: bool = True
    config: EidolonConfig | None = field(default=None, repr=False, compare=False)

    def __post_init__(self) -> None:
        config = self.config or CONFIG
        population = config.population

        if self.energy is None:
            self.energy = population.starting_energy
        if self.hunger is None:
            self.hunger = population.starting_hunger
        if self.age is None:
            self.age = population.starting_age
        if self.vision_radius is None:
            self.vision_radius = population.starting_vision_radius
        if self.recent_positions is None:
            self.recent_positions = deque(maxlen=population.recent_memory_size)
        elif self.recent_positions.maxlen != population.recent_memory_size:
            self.recent_positions = deque(
                self.recent_positions,
                maxlen=population.recent_memory_size,
            )
