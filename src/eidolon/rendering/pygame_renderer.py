import pygame
from eidolon.rendering.renderer import Renderer
from eidolon.world.world import World


# constants
TILE_SIZE = 32
GRASS_COLOR = (94, 181, 72)
BACKGROUND_COLOR = (30, 30, 30)


class PygameRenderer(Renderer):
    def __init__(self, world: World):
        
        self.world = world
        self.tile_size = TILE_SIZE
        pygame.init()
        
        # calculating flexible width and height
        self.window_width = world.width * TILE_SIZE
        self.window_height = world.height * TILE_SIZE
        
        # setting screen width and height
        self.screen = pygame.display.set_mode(
            (
                self.window_width,
                self.window_height
            )
        )
        
        # setting title for the screen
        pygame.display.set_caption("Eidolon")
        
        # importing the images
        self.agent_image = pygame.image.load("assets/agent.png").convert_alpha()
        self.food_image = pygame.image.load("assets/food.png").convert_alpha()
        
        # scaling the images down
        self.agent_image = pygame.transform.smoothscale(self.agent_image, (28, 28))
        self.food_image = pygame.transform.smoothscale(self.food_image, (24, 24))
        
        
    def render(self, simulation):
        
        # fill the background
        self.screen.fill(BACKGROUND_COLOR)
        
        # draw the world
        self.draw_world()
        
        # update the display
        pygame.display.flip()
        
    
    def draw_world(self) -> None:
        for y in range(self.window_height):
            for x in range(self.world.width):
                
                pygame.draw.rect(
                    self.screen,
                    GRASS_COLOR,
                    (
                        x * self.tile_size,
                        y * self.tile_size,
                        self.tile_size,
                        self.tile_size
                    )
                )