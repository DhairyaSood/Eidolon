class NoiseMap:

    def __init__(self, width: int, height: int):
        if width <= 0 or height <= 0:
            raise ValueError("Width and height must be positive integers.")

        self.width = width
        self.height = height
        self.values = [
            [0.0 for _ in range(width)]
            for _ in range(height)
        ]

    def _check_bounds(self, x: int, y: int) -> None:
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise IndexError(
                f"Coordinate ({x}, {y}) is outside NoiseMap "
                f"({self.width} x {self.height})."
            )

    def get(self, x: int, y: int) -> float:
        self._check_bounds(x, y)
        return self.values[y][x]

    def set(self, x: int, y: int, value: float) -> None:
        self._check_bounds(x, y)
        self.values[y][x] = value