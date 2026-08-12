import pygame

from eidolon.generation.world_generator import WorldGenerator
from eidolon.world.biome import Biome


WIDTH = 200
HEIGHT = 200

SEED = 999

WINDOW_WIDTH = WIDTH
WINDOW_HEIGHT = HEIGHT


BIOME_COLORS = {
    Biome.WATER: (40, 100, 200),
    Biome.GRASS: (100, 180, 80),
    Biome.FOREST: (30, 110, 50),
    Biome.DESERT: (220, 190, 90),
    Biome.TUNDRA: (210, 220, 220),
}


def draw_world(
    screen: pygame.Surface,
    world,
) -> None:

    for y in range(world.height):
        for x in range(world.width):

            tile = world.tiles[y][x]

            color = BIOME_COLORS[tile.biome]

            screen.set_at(
                (x, y),
                color,
            )


def main() -> None:

    pygame.init()

    screen = pygame.display.set_mode(
        (WINDOW_WIDTH, WINDOW_HEIGHT)
    )

    pygame.display.set_caption(
        "Eidolon - Biome Map"
    )

    generator = WorldGenerator(SEED)

    world = generator.generate_world(
        WIDTH,
        HEIGHT,
    )

    draw_world(
        screen,
        world,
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