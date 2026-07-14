from eidolon.world.world import World
from eidolon.world.position import Position
from eidolon.agents.agent import Agent
from eidolon.ai.perception import find_visible_food

world = World(width=10, height=10)

world.spawn_food(
    amount=10,
    position=Position(5, 5)
)

world.spawn_food(
    amount=4,
    position=Position(7, 6)
)

world.spawn_food(
    amount=15,
    position=Position(1, 1)
)

world.spawn_food(
    amount=8,
    position=Position(8, 8)
)

agent = Agent(
    id = 1,
    position = Position(6,6),
    vision_radius = 2
)

visible_food = find_visible_food(
    world=world,
    agent=agent,
)

print(f"Agent Position : {agent.position}")
print(f"Vision Radius  : {agent.vision_radius}")
print()

if not visible_food:
    print("No food visible.")
else:
    print("Visible Food:")
    print("-" * 40)

    for food in visible_food:
        print(
            f"Position: {food.position} | "
            f"Amount: {food.amount}"
        )