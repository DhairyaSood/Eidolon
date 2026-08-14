from pathlib import Path

import pygame

from eidolon.core.simulation import Simulation
from eidolon.rendering.renderer import Renderer
from eidolon.world.biome import Biome
from eidolon.world.decoration import DecorationType
from eidolon.world.flora import FloraType
from eidolon.world.world import World


TILE_SIZE = 32

BACKGROUND_COLOR = (30, 30, 30)

BIOME_COLORS = {
    Biome.WATER: (70, 130, 200),
    Biome.GRASS: (94, 181, 72),
    Biome.FOREST: (62, 130, 65),
    Biome.DESERT: (220, 190, 105),
    Biome.TUNDRA: (190, 205, 205),
}


class PygameRenderer(Renderer):

    def __init__(self, world: World):

        self.world = world
        self.tile_size = TILE_SIZE

        pygame.init()

        self.window_width = (
            world.width * self.tile_size
        )

        self.window_height = (
            world.height * self.tile_size
        )

        self.screen = pygame.display.set_mode(
            (
                self.window_width,
                self.window_height,
            )
        )

        pygame.display.set_caption("Eidolon")

        # Resolve the project root from this file instead of
        # relying on the directory from which Python was launched.
        self.project_root = Path(__file__).resolve().parents[3]

        self.assets_path = self.project_root / "assets"

        self.agent_image = self._load_image(
            "agent",
            "agent.png",
            (28, 28),
        )

        self.flora_images = self._load_flora_images()
        self.decoration_images = self._load_decoration_images()

    # ------------------------------------------------------------------
    # Asset loading
    # ------------------------------------------------------------------

    def _load_image(
        self,
        folder: str,
        filename: str,
        size: tuple[int, int],
    ) -> pygame.Surface:

        path = (
            self.assets_path
            / folder
            / filename
        )

        if not path.exists():
            raise FileNotFoundError(
                f"Asset not found: {path}"
            )

        image = pygame.image.load(
            str(path)
        ).convert_alpha()

        return pygame.transform.smoothscale(
            image,
            size,
        )

    def _load_flora_images(
        self,
    ) -> dict[
        FloraType,
        tuple[
            pygame.Surface,
            pygame.Surface | None,
        ],
    ]:

        return {
            FloraType.BUSH: (
                self._load_image(
                    "food-producing",
                    "bush.png",
                    (24, 24),
                ),
                self._load_image(
                    "food-producing",
                    "bush_with_berries.png",
                    (24, 24),
                ),
            ),

            FloraType.CACTUS_1: (
                self._load_image(
                    "food-producing",
                    "cactus_1.png",
                    (24, 24),
                ),
                self._load_image(
                    "food-producing",
                    "cactus_1_with_food.png",
                    (24, 24),
                ),
            ),

            FloraType.CACTUS_2: (
                self._load_image(
                    "food-producing",
                    "cactus_2.png",
                    (24, 24),
                ),
                self._load_image(
                    "food-producing",
                    "cactus_2_with_food.png",
                    (24, 24),
                ),
            ),

            FloraType.TREE_1: (
                self._load_image(
                    "food-producing",
                    "tree_1.png",
                    (28, 28),
                ),
                self._load_image(
                    "food-producing",
                    "tree_1_with_food.png",
                    (28, 28),
                ),
            ),

            FloraType.TREE_2: (
                self._load_image(
                    "food-producing",
                    "tree_2.png",
                    (28, 28),
                ),
                self._load_image(
                    "food-producing",
                    "tree_2_with_food.png",
                    (28, 28),
                ),
            ),

            # Mushroom does not currently have a separate
            # food-bearing asset.
            FloraType.MUSHROOM: (
                self._load_image(
                    "food-producing",
                    "mushroom.png",
                    (20, 20),
                ),
                None,
            ),
        }

    def _load_decoration_images(
        self,
    ) -> dict[
        DecorationType,
        pygame.Surface,
    ]:

        return {
            DecorationType.FLOWER_1: self._load_image(
                "decorations",
                "flower_1.png",
                (20, 20),
            ),

            DecorationType.FLOWER_2: self._load_image(
                "decorations",
                "flower_2.png",
                (20, 20),
            ),

            DecorationType.FLOWER_3: self._load_image(
                "decorations",
                "flower_3.png",
                (20, 20),
            ),

            DecorationType.PEBBLE: self._load_image(
                "decorations",
                "pebble.png",
                (16, 16),
            ),

            DecorationType.PEBBLES: self._load_image(
                "decorations",
                "pebbles.png",
                (20, 20),
            ),

            DecorationType.PEBBLE_WITH_SNOW: self._load_image(
                "decorations",
                "pebble_with_snow.png",
                (16, 16),
            ),

            DecorationType.PEBBLES_WITH_SNOW: self._load_image(
                "decorations",
                "pebbles_with_snow.png",
                (20, 20),
            ),

            DecorationType.ROCK_1: self._load_image(
                "decorations",
                "rock_1.png",
                (22, 22),
            ),

            DecorationType.ROCK_2: self._load_image(
                "decorations",
                "rock_2.png",
                (22, 22),
            ),

            DecorationType.ROCK_WITH_SNOW: self._load_image(
                "decorations",
                "rock_with_snow.png",
                (22, 22),
            ),
        }

    # ------------------------------------------------------------------
    # Main rendering
    # ------------------------------------------------------------------

    def render(
        self,
        simulation: Simulation,
    ) -> None:

        self.screen.fill(
            BACKGROUND_COLOR
        )

        # Bottom layer: biome terrain.
        self.draw_world()

        # Environmental decorations.
        self.draw_decorations()

        # Food-producing flora.
        self.draw_flora()

        # Agents are currently the top layer.
        self.draw_agents(simulation)

        pygame.display.flip()

    # ------------------------------------------------------------------
    # World / terrain
    # ------------------------------------------------------------------

    def draw_world(self) -> None:

        for y in range(self.world.height):
            for x in range(self.world.width):

                tile = self.world.tiles[y][x]

                biome_color = BIOME_COLORS.get(
                    tile.biome,
                    BACKGROUND_COLOR,
                )

                pygame.draw.rect(
                    self.screen,
                    biome_color,
                    (
                        x * self.tile_size,
                        y * self.tile_size,
                        self.tile_size,
                        self.tile_size,
                    ),
                )

    # ------------------------------------------------------------------
    # Decorations
    # ------------------------------------------------------------------

    def draw_decorations(self) -> None:

        for y in range(self.world.height):
            for x in range(self.world.width):

                tile = self.world.tiles[y][x]

                if tile.decoration is None:
                    continue

                image = self.decoration_images.get(
                    tile.decoration
                )

                if image is None:
                    continue

                pixel_x = (
                    x * self.tile_size
                    + (
                        self.tile_size
                        - image.get_width()
                    ) // 2
                )

                pixel_y = (
                    y * self.tile_size
                    + (
                        self.tile_size
                        - image.get_height()
                    ) // 2
                )

                self.screen.blit(
                    image,
                    (
                        pixel_x,
                        pixel_y,
                    ),
                )

    # ------------------------------------------------------------------
    # Food-producing flora
    # ------------------------------------------------------------------

    def draw_flora(self) -> None:

        for y in range(self.world.height):
            for x in range(self.world.width):

                tile = self.world.tiles[y][x]

                if tile.flora is None:
                    continue

                images = self.flora_images.get(
                    tile.flora
                )

                if images is None:
                    continue

                normal_image, food_image = images

                # A food-bearing visual is used whenever
                # the flora currently contains food.
                if (
                    food_image is not None
                    and tile.food > 0
                ):
                    image = food_image

                else:
                    image = normal_image

                if image is None:
                    continue

                pixel_x = (
                    x * self.tile_size
                    + (
                        self.tile_size
                        - image.get_width()
                    ) // 2
                )

                pixel_y = (
                    y * self.tile_size
                    + (
                        self.tile_size
                        - image.get_height()
                    ) // 2
                )

                self.screen.blit(
                    image,
                    (
                        pixel_x,
                        pixel_y,
                    ),
                )

    # ------------------------------------------------------------------
    # Agents
    # ------------------------------------------------------------------

    def draw_agents(
        self,
        simulation: Simulation,
    ) -> None:

        for agent in simulation.agents:

            if not agent.alive:
                continue

            pixel_x = (
                agent.position.x * self.tile_size
                + (
                    self.tile_size
                    - self.agent_image.get_width()
                ) // 2
            )

            pixel_y = (
                agent.position.y * self.tile_size
                + (
                    self.tile_size
                    - self.agent_image.get_height()
                ) // 2
            )

            self.screen.blit(
                self.agent_image,
                (
                    pixel_x,
                    pixel_y,
                ),
            )