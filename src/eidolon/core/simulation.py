from __future__ import annotations

import random

from eidolon.agents.agent import Agent
from eidolon.agents.physiology import Physiology
from eidolon.ai.decision import choose_food_target
from eidolon.ai.perception import find_visible_food
from eidolon.config import CONFIG, EidolonConfig
from eidolon.core.clock import SimulationClock
from eidolon.core.food_system import FoodSystem
from eidolon.world.geometry import MOVEMENT_DIRECTIONS
from eidolon.world.position import Position
from eidolon.world.world import World


class Simulation:
    """Orchestrate the Eidolon simulation.

    Simulation owns tick ordering and system coordination.
    Domain-specific biological calculations are delegated to
    Physiology, while FoodSystem remains authoritative over
    world food resources.
    """

    def __init__(
        self,
        world: World,
        agents: list[Agent],
        clock: SimulationClock,
        seed: int | None = None,
        config: EidolonConfig | None = None,
        rng: random.Random | None = None,
    ):
        self.world = world
        self.agents = agents
        self.clock = clock
        self.config = config or CONFIG

        runtime_seed = (
            self.config.run.seed
            if seed is None
            else seed
        )

        self.random = (
            rng
            if rng is not None
            else random.Random(runtime_seed)
        )

        self.food_system = FoodSystem(self.config)

        for agent in self.agents:
            agent.config = self.config

    def step(self) -> None:
        """Advance the simulation by one tick."""

        self.food_system.grow(
            self.world,
            delta_time=1.0,
        )

        self.update_all_agents()
        self.clock.advance()

    def update_all_agents(self) -> None:
        """Update every living agent for the current tick."""

        for agent in self.agents:
            self.update_agent(agent)

    def update_agent(self, agent: Agent) -> None:
        """Advance one agent through its current tick."""

        if not agent.alive:
            return

        self.update_needs(agent)

        if not agent.alive:
            return

        visible_food = find_visible_food(
            world=self.world,
            agent=agent,
        )

        target = choose_food_target(
            visible_food=visible_food,
            agent=agent,
            config=self.config,
        )

        if target is not None:
            self.move_towards(
                agent=agent,
                target=target.position,
            )
        else:
            self.wander(agent)

        self.eat(agent)

    def update_needs(self, agent: Agent) -> None:
        """Apply phenotype-dependent physiological changes."""

        if agent.phenotype is None:
            raise RuntimeError(
                "Agent must have a phenotype before physiology "
                "can be updated."
            )

        effects = Physiology.calculate_effects(
            phenotype=agent.phenotype,
            config=self.config,
            delta_time=1.0,
        )

        agent.hunger = min(
            self.config.needs.maximum_hunger,
            agent.hunger + effects.hunger_increase,
        )

        agent.energy = max(
            0.0,
            agent.energy - effects.energy_expenditure,
        )

        agent.age += 1

        if agent.energy <= 0.0:
            agent.alive = False

    def eat(self, agent: Agent) -> None:
        """Consume food and apply phenotype-dependent benefits."""

        if agent.phenotype is None:
            raise RuntimeError(
                "Agent must have a phenotype before eating."
            )

        food_eaten = self.food_system.consume(
            world=self.world,
            position=agent.position,
            amount=self.config.needs.fixed_food_request,
        )

        if food_eaten <= 0.0:
            return

        energy_gained = Physiology.calculate_food_energy(
            phenotype=agent.phenotype,
            config=self.config,
            food_amount=food_eaten,
        )

        hunger_reduction = (
            Physiology.calculate_food_hunger_reduction(
                phenotype=agent.phenotype,
                config=self.config,
                food_amount=food_eaten,
            )
        )

        agent.hunger = max(
            0.0,
            agent.hunger - hunger_reduction,
        )

        agent.energy = min(
            self.config.needs.maximum_energy,
            agent.energy + energy_gained,
        )

    def move(
        self,
        agent: Agent,
        dx: int,
        dy: int,
    ) -> None:
        """Move an agent by one valid grid step."""

        new_position = Position(
            agent.position.x + dx,
            agent.position.y + dy,
        )

        if not self.world.is_inside(new_position):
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
        """Move one step toward a target position."""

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

    @staticmethod
    def direction_to(
        current: int,
        target: int,
    ) -> int:
        """Return the unit direction from current toward target."""

        if current < target:
            return 1

        if current > target:
            return -1

        return 0

    def get_valid_moves(
        self,
        agent: Agent,
    ) -> list[tuple[int, int]]:
        """Return valid movement directions for an agent."""

        valid_moves: list[tuple[int, int]] = []

        for dx, dy in MOVEMENT_DIRECTIONS:
            next_position = Position(
                agent.position.x + dx,
                agent.position.y + dy,
            )

            if not self.world.is_inside(next_position):
                continue

            if next_position in agent.recent_positions:
                continue

            valid_moves.append((dx, dy))

        return valid_moves

    def wander(self, agent: Agent) -> None:
        """Move randomly when no food target is available."""

        valid_moves = self.get_valid_moves(agent)

        if not valid_moves:
            return

        dx, dy = self.random.choice(valid_moves)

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
        """Return whether another living agent occupies a position."""

        return any(
            agent is not current_agent
            and agent.alive
            and agent.position == position
            for agent in self.agents
        )