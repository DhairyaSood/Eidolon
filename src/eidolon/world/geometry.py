from eidolon.world.position import Position


MOVEMENT_DIRECTIONS = (
    (-1, -1),
    (0, -1),
    (1, -1),
    (-1, 0),
    (1, 0),
    (-1, 1),
    (0, 1),
    (1, 1),
)

def manhattan_distance(a: Position, b: Position) -> int:
    """
    Distance when movement is only horizontal/vertical.
    """
    return abs(a.x - b.x) + abs(a.y - b.y)


def chebyshev_distance(a: Position, b: Position) -> int:
    """
    Distance when diagonal movement costs the same as
    horizontal and vertical movement.
    """
    return max(
        abs(a.x - b.x),
        abs(a.y - b.y),
    )


def euclidean_distance_squared(a: Position, b: Position) -> int:
    """
    Squared Euclidean distance.

    Useful when comparing distances without needing
    the expensive square root.
    """
    dx = a.x - b.x
    dy = a.y - b.y

    return dx * dx + dy * dy


def euclidean_distance(a: Position, b: Position) -> float:
    """
    Straight-line distance between two positions.
    """
    return euclidean_distance_squared(a, b) ** 0.5