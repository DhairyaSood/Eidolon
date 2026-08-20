from collections import deque
from dataclasses import dataclass, field

from eidolon.config import CONFIG
from eidolon.world.position import Position


@dataclass
class Agent:
    """
    Current agent state.

    Biological traits will eventually become a separate, explicit layer.
    """

    id: int

    position: Position

    energy: float = field(
        default_factory=lambda: (
            CONFIG.population.starting_energy
        )
    )

    hunger: float = field(
        default_factory=lambda: (
            CONFIG.population.starting_hunger
        )
    )

    age: int = field(
        default_factory=lambda: (
            CONFIG.population.starting_age
        )
    )

    vision_radius: int = field(
        default_factory=lambda: (
            CONFIG.population.starting_vision_radius
        )
    )

    recent_positions: deque[Position] = field(
        default_factory=lambda: deque(
            maxlen=CONFIG.population.recent_memory_size
        )
    )

    alive: bool = True