from eidolon.world.world import World
from eidolon.world.position import Position

world = World(4,3)

tile = world.get_tile(Position(20,1))

print(tile)