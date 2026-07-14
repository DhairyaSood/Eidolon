from dataclasses import dataclass
from eidolon.world.position import Position

@dataclass
class Agent:
    id: int
    position: Position
    energy: float = 100.0
    hunger: float = 0.0
    age: int = 0
    vision_radius: int = 2
    alive: bool = True