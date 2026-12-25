from __future__ import annotations

import random

from eidolon.agents.agent import Agent
from eidolon.agents.physiology import Physiology
from eidolon.agents.reproduction import (
    ReproductionSystem,
    is_reproduction_eligible,
)
from eidolon.ai.decision import choose_food_target
from eidolon.ai.perception import find_visible_food
from eidolon.config import CONFIG, EidolonConfig
from eidolon.core.clock import SimulationClock
from eidolon.core.events import EventKind, EventLog
from eidolon.core.food_system import FoodSystem
from eidolon.core.population_lifecycle import PopulationLifecycle
from eidolon.core.rng import RngStreamName, RngStreams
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
        rng_streams: RngStreams | None = None,
        next_agent_id: int | None = None,
        population_lifecycle: PopulationLifecycle | None = None,
        event_log: EventLog | None = None,
    ):
        self.world = world
        self.agents = agents
        self.clock = clock
        self.config = config or CONFIG
        self.event_log = event_log

        runtime_seed = (
            self.config.run.seed
            if seed is None
            else seed
        )

        # Initialize or restore RNG streams
        if rng_streams is not None:
            self.rng_streams = rng_streams
        else:
            self.rng_streams = RngStreams(runtime_seed)

        self.reproduction_system = ReproductionSystem()
        initial_population = sum(
            1 for agent in agents if agent.alive
        )
        self.population_lifecycle = (
            population_lifecycle
            if population_lifecycle is not None
            else PopulationLifecycle(
                initial_population=initial_population,
            )
        )
        self.next_agent_id = (
            next_agent_id
            if next_agent_id is not None
            else max(
                (agent.id for agent in agents),
                default=0,
            )
            + 1
        )
        self._occupancy_index: dict[
            Position,
            list[Agent],
        ] | None = None

        # Use flora_spread stream for food system spread, flora_death for die
        self.food_system = FoodSystem(
            self.config,
            rng=self.rng_streams.get(RngStreamName.FLORA_SPREAD),
            death_rng=self.rng_streams.get(RngStreamName.FLORA_DEATH),
        )

        for agent in self.agents:
            agent.config = self.config

    # Backward-compatibility properties for existing code
    @property
    def random(self) -> random.Random:
        return self.rng_streams.get(RngStreamName.GENERAL)

    @property
    def reproduction_rng(self) -> random.Random:
        return self.rng_streams.get(RngStreamName.REPRODUCTION)

    @property
    def mutation_rng(self) -> random.Random:
        return self.rng_streams.get(RngStreamName.MUTATION)

    @property
    def mortality_rng(self) -> random.Random:
        return self.rng_streams.get(RngStreamName.MORTALITY)

    @property
    def flora_spread_rng(self) -> random.Random:
        return self.rng_streams.get(RngStreamName.FLORA_SPREAD)

    @property
    def flora_death_rng(self) -> random.Random:
        return self.rng_streams.get(RngStreamName.FLORA_DEATH)

    def step(self) -> None:
        """Advance the simulation by one tick."""

        self.food_system.grow(
            self.world,
            delta_time=1.0,
        )

        self.food_system.spread(self.world)

        self.food_system.die(self.world)

        self.update_all_agents()
        self.run_reproduction_pass()
        self.clock.advance()

    def run_reproduction_pass(self):
        """Run a reproduction pass and append successful newborns."""
        result = self.reproduction_system.reproduce(
            world=self.world,
            agents=tuple(self.agents),
            tick=self.clock.tick,
            next_agent_id=self.next_agent_id,
            config=self.config,
            reproduction_rng=self.reproduction_rng,
            mutation_rng=self.mutation_rng,
        )
        self.agents.extend(result.offspring)
        self.next_agent_id += result.successful_births
        self.population_lifecycle.reproduction_attempts += (
            result.attempted_pairs
        )
        self.population_lifecycle.successful_matings += (
            result.successful_births
        )
        self.population_lifecycle.births += (
            result.successful_births
        )
        self.population_lifecycle.mutation_events += (
            result.mutation_events
        )
        
        # Log birth events if event_log is configured
        if self.event_log is not None:
            for child in result.offspring:
                parent_ids = tuple(sorted(
                    p.id for p in self.agents 
                    if p.alive and child.id in p.identity.parent_ids if hasattr(p, 'identity')
                ))
                # Get parent IDs from child's identity
                parent_ids = child.identity.parent_ids
                self.event_log.log(
                    tick=self.clock.tick,
                    kind=EventKind.BIRTH,
                    agent_ids=(child.id,),
                    position=child.position,
                    data={
                        "parent_count": len(parent_ids) if parent_ids else 0,
                    },
                )
        
        return result

    def update_all_agents(self) -> None:
        """Update every living agent for the current tick.

        Agents are processed in a deterministic but fair order:
        first sorted by agent ID, then shuffled using the ORDER RNG stream
        to prevent any systematic advantage for agents with lower IDs.
        """

        self._occupancy_index = {}
        for agent in self.agents:
            if agent.alive:
                self._occupancy_index.setdefault(
                    agent.position,
                    [],
                ).append(agent)

        # Build sorted list of living agents by ID for deterministic base order
        living_agents = [a for a in self.agents if a.alive]
        living_agents.sort(key=lambda a: a.id)

        # Shuffle using ORDER stream for fairness
        order_rng = self.rng_streams.get(RngStreamName.ORDER)
        order_rng.shuffle(living_agents)

        try:
            for agent in living_agents:
                self.update_agent(agent)
        finally:
            self._occupancy_index = None

    def update_agent(self, agent: Agent) -> None:
        """Advance one agent through its current tick."""

        if not agent.alive:
            return

        self.update_needs(agent)

        if not agent.alive:
            return

        if self.seek_mate(agent):
            self.eat(agent)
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

    def seek_mate(self, agent: Agent) -> bool:
        """Sometimes move a healthy, ready agent toward its nearest viable mate."""

        if not is_reproduction_eligible(
            agent,
            tick=self.clock.tick,
            config=self.config,
        ):
            return False

        if (
            self.random.random()
            >= self.config.reproduction.mate_seeking_probability
        ):
            return False

        target = self._nearest_viable_mate(agent)
        if target is None:
            return False

        self.move_towards(agent, target.position)
        return True

    def _nearest_viable_mate(self, agent: Agent) -> Agent | None:
        assert agent.phenotype is not None

        def is_viable_mate(other: Agent) -> bool:
            return (
                other is not agent
                and other.phenotype is not None
                and other.phenotype.sex != agent.phenotype.sex
                and is_reproduction_eligible(
                    other,
                    tick=self.clock.tick,
                    config=self.config,
                )
            )

        def distance_to(other: Agent) -> int:
            return max(
                abs(agent.position.x - other.position.x),
                abs(agent.position.y - other.position.y),
            )

        if self._occupancy_index is None:
            return min(
                (
                    other
                    for other in self.agents
                    if is_viable_mate(other)
                ),
                key=lambda other: (distance_to(other), other.id),
                default=None,
            )

        for radius in range(1, max(self.world.width, self.world.height) + 1):
            ring = {
                Position(agent.position.x + dx, agent.position.y + dy)
                for dx in range(-radius, radius + 1)
                for dy in (-radius, radius)
            }
            ring.update(
                Position(agent.position.x + dx, agent.position.y + dy)
                for dx in (-radius, radius)
                for dy in range(-radius + 1, radius)
            )
            mates = [
                other
                for position in sorted(
                    ring,
                    key=lambda position: (position.x, position.y),
                )
                if self.world.is_inside(position)
                for other in self._occupancy_index.get(position, ())
                if is_viable_mate(other)
            ]
            if mates:
                return min(mates, key=lambda other: other.id)

        return None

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

        if self._dies_this_tick(agent):
            # Determine death kind for event logging
            death_kind = EventKind.DEATH
            if agent.energy <= 0.0:
                death_kind = EventKind.STARVATION

            if self.event_log is not None:
                self.event_log.log(
                    tick=self.clock.tick,
                    kind=death_kind,
                    agent_ids=(agent.id,),
                    position=agent.position,
                )

            self.population_lifecycle.deaths += 1
            agent.alive = False
            self._remove_from_occupancy_index(agent)
            return

        self._update_reproductive_drive(agent)

    def _dies_this_tick(
        self,
        agent: Agent,
    ) -> bool:
        mortality = self.config.mortality
        probabilities = [mortality.random_death_probability]

        if agent.age <= mortality.newborn_mortality_age:
            probabilities.append(
                mortality.newborn_mortality_probability
            )
        if agent.age >= mortality.old_age_start:
            probabilities.append(
                mortality.old_age_death_probability
            )
        if agent.energy <= 0.0:
            probabilities.append(
                self.config.needs.starvation_death_probability
            )

        survival_probability = 1.0
        for probability in probabilities:
            survival_probability *= 1.0 - probability

        death_probability = 1.0 - survival_probability
        return (
            death_probability > 0.0
            and self.mortality_rng.random() < death_probability
        )

    def _update_reproductive_drive(
        self,
        agent: Agent,
    ) -> None:
        reproduction = self.config.reproduction
        required_energy = (
            reproduction.parent_energy_cost
            + reproduction.minimum_energy_after_cost
        )
        if (
            agent.age >= reproduction.maturity_age
            and agent.hunger <= reproduction.maximum_hunger
            and agent.energy >= required_energy
        ):
            agent.reproductive_drive = min(
                1.0,
                agent.reproductive_drive
                + reproduction.drive_increase_per_tick,
            )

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

        old_position = agent.position
        self._remove_from_occupancy_index(agent)
        agent.recent_positions.append(
            old_position
        )
        agent.position = new_position
        if self._occupancy_index is not None:
            self._occupancy_index.setdefault(
                new_position,
                [],
            ).append(agent)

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

        if self._occupancy_index is not None:
            return any(
                agent is not current_agent and agent.alive
                for agent in self._occupancy_index.get(position, ())
            )

        return any(
            agent is not current_agent
            and agent.alive
            and agent.position == position
            for agent in self.agents
        )

    def _remove_from_occupancy_index(
        self,
        agent: Agent,
    ) -> None:
        if self._occupancy_index is None:
            return

        occupants = self._occupancy_index.get(agent.position)
        if occupants is None:
            return

        occupants[:] = [
            occupant
            for occupant in occupants
            if occupant is not agent
        ]
        if not occupants:
            del self._occupancy_index[agent.position]