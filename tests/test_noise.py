import pygame

from eidolon.generation.world_generator import WorldGenerator


WIDTH = 200
HEIGHT = 200

SEED = 42

WINDOW_WIDTH = WIDTH * 3
WINDOW_HEIGHT = HEIGHT


def value_to_color(value: float) -> tuple[int, int, int]:
    intensity = int(value * 255)

    return intensity, intensity, intensity


def draw_map(
    screen: pygame.Surface,
    noise_map,
    offset_x: int,
) -> None:

    for y in range(noise_map.height):
        for x in range(noise_map.width):
            value = noise_map.get(x, y)

            color = value_to_color(value)

            screen.set_at(
                (offset_x + x, y),
                color,
            )

def print_map_stats(name: str, noise_map) -> None:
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

def main() -> None:
    pygame.init()

    screen = pygame.display.set_mode(
        (WINDOW_WIDTH, WINDOW_HEIGHT)
    )

    pygame.display.set_caption(
        "Eidolon - Environmental Maps"
    )

    generator = WorldGenerator(SEED)

    elevation = generator.generate_elevation(
        WIDTH,
        HEIGHT,
    )

    temperature = generator.generate_temperature(
        WIDTH,
        HEIGHT,
    )

    moisture = generator.generate_moisture(
        WIDTH,
        HEIGHT,
    )
    
    print_map_stats("Elevation", elevation)
    print_map_stats("Temperature", temperature)
    print_map_stats("Moisture", moisture)

    draw_map(
        screen,
        elevation,
        0,
    )

    draw_map(
        screen,
        temperature,
        WIDTH,
    )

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