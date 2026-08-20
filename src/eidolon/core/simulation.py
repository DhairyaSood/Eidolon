import random

from eidolon.agents.agent import Agent
from eidolon.ai.decision import choose_food_target
from eidolon.ai.perception import find_visible_food
from eidolon.config import CONFIG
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

        runtime_seed = (
            CONFIG.run.seed
            if seed is None
            else seed
        )

        self.random = random.Random(
            runtime_seed
        )

        self.food_system = FoodSystem()

    def step(self) -> None:
        """
        Advance the simulation by one simulation tick.
        """

        self.food_system.grow(
            world=self.world,
            delta_time=1.0,
        )

        self.update_all_agents()

        self.clock.advance()

    def update_all_agents(self) -> None:
        for agent in self.agents:
            self.update_agent(agent)

    def update_agent(
        self,
        agent: Agent,
    ) -> None:

        if not agent.alive:
            return

        self.update_needs(
            agent
        )

        visible_food = find_visible_food(
            world=self.world,
            agent=agent,
        )

        target = choose_food_target(
            visible_food=visible_food,
            agent=agent,
        )

        if target is not None:
            self.move_towards(
                agent=agent,
                target=target.position,
            )
        else:
            self.wander(
                agent
            )

        self.eat(
            agent
        )

    def update_needs(
        self,
        agent: Agent,
    ) -> None:
        """
        Current prototype physiology.

        This deliberately remains simple until the biological phenotype
        system is designed.
        """

        agent.hunger = min(
            CONFIG.needs.maximum_hunger,
            agent.hunger
            + CONFIG.needs.hunger_increase_per_tick,
        )

        agent.energy = max(
            0.0,
            agent.energy
            - CONFIG.needs.energy_drain_per_tick,
        )

        agent.age += 1

        if agent.energy <= 0.0:
            agent.alive = False

    def eat(
        self,
        agent: Agent,
    ) -> None:

        food_eaten = self.food_system.consume(
            world=self.world,
            position=agent.position,
            amount=CONFIG.needs.fixed_food_request,
        )

        agent.hunger = max(
            0.0,
            agent.hunger
            - (
                food_eaten
                * CONFIG.needs.hunger_reduction_per_food
            ),
        )

        agent.energy = min(
            CONFIG.needs.maximum_energy,
            agent.energy
            + (
                food_eaten
                * CONFIG.needs.energy_per_food
            ),
        )

    def move(
        self,
        agent: Agent,
        dx: int,
        dy: int,
    ) -> None:

        new_position = Position(
            agent.position.x + dx,
            agent.position.y + dy,
        )

        if not self.world.is_inside(
            new_position
        ):
            return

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

            if not self.world.is_inside(
                next_position
            ):
                continue

            if (
                next_position
                in agent.recent_positions
            ):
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