from dataclasses import dataclass
from eidolon.world.position import Position

@dataclass
class Agent():
    id: int
    position: Position
    energy: float = 100.0
    hunger: float = 0.0
    age: int = 0
    alive: bool = True