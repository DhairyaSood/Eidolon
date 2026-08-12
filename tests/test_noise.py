import pygame

from eidolon.generation.world_generator import WorldGenerator


WIDTH = 200
HEIGHT = 200

SEED = 999

WINDOW_WIDTH = WIDTH * 3
WINDOW_HEIGHT = HEIGHT


def value_to_color(
    value: float,
) -> tuple[int, int, int]:

    intensity = int(value * 255)

    return (
        intensity,
        intensity,
        intensity,
    )


def draw_map(
    screen: pygame.Surface,
    noise_map,
    offset_x: int,
) -> None:

    for y in range(noise_map.height):
        for x in range(noise_map.width):

            value = noise_map.get(
                x,
                y,
            )

            color = value_to_color(
                value
            )

            screen.set_at(
                (
                    offset_x + x,
                    y,
                ),
                color,
            )


def print_map_stats(
    name: str,
    noise_map,
) -> None:

    values = [
        noise_map.get(x, y)
        for y in range(noise_map.height)
        for x in range(noise_map.width)
    ]

    minimum = min(values)
    maximum = max(values)
    average = sum(values) / len(values)

    print(f"{name}:")
    print(f"  Minimum: {minimum:.3f}")
    print(f"  Maximum: {maximum:.3f}")
    print(f"  Average: {average:.3f}")


def print_temperature_distribution(
    noise_map,
) -> None:

    ranges = [
        ("0.00 - 0.20", 0.00, 0.20),
        ("0.20 - 0.30", 0.20, 0.30),
        ("0.30 - 0.40", 0.30, 0.40),
        ("0.40 - 0.50", 0.40, 0.50),
        ("0.50 - 0.60", 0.50, 0.60),
        ("0.60 - 0.70", 0.60, 0.70),
        ("0.70 - 0.80", 0.70, 0.80),
        ("0.80 - 1.00", 0.80, 1.01),
    ]

    values = [
        noise_map.get(x, y)
        for y in range(noise_map.height)
        for x in range(noise_map.width)
    ]

    total = len(values)

    print("\nTemperature distribution:")

    for name, minimum, maximum in ranges:

        count = sum(
            minimum <= value < maximum
            for value in values
        )

        percentage = (
            count / total
        ) * 100

        print(
            f"{name}: "
            f"{count:6} "
            f"({percentage:6.2f}%)"
        )


def main() -> None:

    pygame.init()

    screen = pygame.display.set_mode(
        (
            WINDOW_WIDTH,
            WINDOW_HEIGHT,
        )
    )

    pygame.display.set_caption(
        "Eidolon - Environmental Maps"
    )

    generator = WorldGenerator(
        SEED
    )

    # Elevation is generated first because
    # temperature depends partly on elevation.
    elevation = generator.generate_elevation(
        WIDTH,
        HEIGHT,
    )

    temperature = generator.generate_temperature(
        WIDTH,
        HEIGHT,
        elevation,
    )

    moisture = generator.generate_moisture(
        WIDTH,
        HEIGHT,
    )

    print_map_stats(
        "Elevation",
        elevation,
    )

    print_map_stats(
        "Temperature",
        temperature,
    )

    print_map_stats(
        "Moisture",
        moisture,
    )

    print_temperature_distribution(
        temperature
    )

    # Elevation
    draw_map(
        screen,
        elevation,
        0,
    )

    # Temperature
    draw_map(
        screen,
        temperature,
        WIDTH,
    )

    # Moisture
    draw_map(
        screen,
        moisture,
        WIDTH * 2,
    )

    pygame.display.flip()

    running = True

    while running:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

    pygame.quit()


if __name__ == "__main__":
    main()