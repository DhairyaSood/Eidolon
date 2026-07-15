import pygame
from eidolon.rendering.renderer import Renderer
from eidolon.world.world import World
from eidolon.world.position import Position
from eidolon.core.simulation import Simulation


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
        
        
    def render(self, simulation: Simulation):
        
        # fill the background
        self.screen.fill(BACKGROUND_COLOR)
        
        # draw the world
        self.draw_world()
        
        # draw the food
        self.draw_food()
        
        # draw the agents
        self.draw_agents(simulation)
        
        # update the display
        pygame.display.flip()
        
    
    def draw_world(self) -> None:
        for y in range(self.world.height):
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
                
    def draw_food(self) -> None:
        for y in range(self.world.height):
            for x in range(self.world.width):
                
                # getting each tile
                tile = self.world.get_tile(Position(x,y))
                
                # guard clause if no food
                if tile.food <=0 :
                    continue
                
                # giving padding to the food png
                pixel_x = x * self.tile_size + 4
                pixel_y = y * self.tile_size + 4
                
                # drawing the food
                self.screen.blit(
                    self.food_image,
                    (pixel_x, pixel_y)
                )
                
    def draw_agents(self, simulation: Simulation) -> None:
        
        # looping through each agent
        for agent in simulation.agents:
            if not agent.alive:
                continue
            
            # adding padding for agent
            pixel_x = agent.position.x * self.tile_size + 2
            pixel_y = agent.position.y * self.tile_size + 2
            
            # drawing the agent
            self.screen.blit(self.agent_image, (pixel_x, pixel_y))