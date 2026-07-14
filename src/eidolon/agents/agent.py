from dataclasses import dataclass, field
from collections import deque

from eidolon.world.position import Position

# CONSTANTS

RECENT_MEMORY_SIZE = 5


@dataclass
class Agent:
    id: int
    position: Position
    energy: float = 100.0
    hunger: float = 0.0
    age: int = 0
    vision_radius: int = 2
    
    # deque is mutable, this line ensures each agent has a unique starting deque
    # else python assigns all of them the same one
    recent_positions: deque[Position] = field(
        default_factory=lambda: deque(maxlen=RECENT_MEMORY_SIZE)
    )
    
    alive: bool = True