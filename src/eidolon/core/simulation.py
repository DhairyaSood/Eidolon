import random

from eidolon.agents.agent import Agent
from eidolon.ai.decision import choose_food_target
from eidolon.ai.perception import find_visible_food
from eidolon.core.clock import SimulationClock
from eidolon.core.food_system import FoodSystem
from eidolon.world.geometry import MOVEMENT_DIRECTIONS
from eidolon.world.position import Position
from eidolon.world.world import World


class Simulation:

    def __init__(
        self,
        world: World,
        agents: list[Agent],
        clock: SimulationClock,
        seed: int | None = None,
    ):
        self.world = world
        self.agents = agents
        self.clock = clock

        self.random = random.Random(seed)
        self.food_system = FoodSystem()

    def step(self) -> None:
        """
        Advance the simulation by one simulation tick.
        """

        # Runtime environmental systems update first.
        self.food_system.grow(
            world=self.world,
            delta_time=1.0,
        )

        # Agents perceive, decide, move and interact.
        self.update_all_agents()

        # Advance simulation time.
        self.clock.advance()

    def update_all_agents(self) -> None:

        for agent in self.agents:
            self.update_agent(agent)

    def update_agent(
        self,
        agent: Agent,
    ) -> None:

        # Skip dead agents.
        if not agent.alive:
            return

        self.update_needs(agent)

        # Perception
        visible_food = find_visible_food(
            world=self.world,
            agent=agent,
        )

        # Decision
        target = choose_food_target(
            visible_food=visible_food,
            agent=agent,
        )

        # Action
        if target is not None:
            self.move_towards(
                agent=agent,
                target=target.position,
            )
        else:
            self.wander(agent)

        # Interaction
        self.eat(agent)

    def update_needs(
        self,
        agent: Agent,
    ) -> None:

        # Update agent status.
        agent.hunger += 0.25
        agent.energy -= 0.5
        agent.age += 1

        # Check for death.
        if agent.energy <= 0:
            agent.alive = False

    def eat(
        self,
        agent: Agent,
    ) -> None:

        food_eaten = self.food_system.consume(
            world=self.world,
            position=agent.position,
            amount=1.0,
        )

        # FoodSystem determines the actual amount consumed.
        agent.hunger = max(
            0.0,
            agent.hunger - food_eaten,
        )

        agent.energy = min(
            100.0,
            agent.energy + food_eaten,
        )

    def move(
        self,
        agent: Agent,
        dx: int,
        dy: int,
    ) -> None:

        new_x = agent.position.x + dx
        new_y = agent.position.y + dy

        new_position = Position(
            new_x,
            new_y,
        )

        # Check world boundaries.
        if not self.world.is_inside(new_position):
            return

        # Check whether another agent occupies the position.
        if self.is_occupied(
            new_position,
            agent,
        ):
            return

        agent.recent_positions.append(
            agent.position
        )

        agent.position = new_position

    def move_towards(
        self,
        agent: Agent,
        target: Position,
    ) -> None:

        dx = self.direction_to(
            agent.position.x,
            target.x,
        )

        dy = self.direction_to(
            agent.position.y,
            target.y,
        )

        self.move(
            agent,
            dx,
            dy,
        )

    def direction_to(
        self,
        current: int,
        target: int,
    ) -> int:

        if current < target:
            return 1

        if current > target:
            return -1

        return 0

    def get_valid_moves(
        self,
        agent: Agent,
    ) -> list[tuple[int, int]]:

        valid_moves = []

        for dx, dy in MOVEMENT_DIRECTIONS:

            next_position = Position(
                agent.position.x + dx,
                agent.position.y + dy,
            )

            # Check world boundary.
            if not self.world.is_inside(
                next_position
            ):
                continue

            # Avoid recently visited positions.
            if next_position in agent.recent_positions:
                continue

            valid_moves.append(
                (dx, dy)
            )

        return valid_moves

    def wander(
        self,
        agent: Agent,
    ) -> None:

        valid_moves = self.get_valid_moves(
            agent
        )

        if not valid_moves:
            return

        dx, dy = self.random.choice(
            valid_moves
        )

        self.move(
            agent,
            dx,
            dy,
        )

    def is_occupied(
        self,
        position: Position,
        current_agent: Agent,
    ) -> bool:

        for agent in self.agents:

            if agent is current_agent:
                continue

            if not agent.alive:
                continue

            if agent.position == position:
                return True

        return False