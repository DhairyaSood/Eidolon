import random

from eidolon.config import EidolonConfig
from eidolon.generation.agent_generator import AgentGenerator
from eidolon.generation.decoration_generator import DecorationGenerator
from eidolon.generation.food_generator import FoodGenerator
from eidolon.generation.world_generator import WorldGenerator


def test_default_launch_configuration_generates_around_one_thousand_agents() -> None:
    config = EidolonConfig()
    seed = config.run.seed
    world = WorldGenerator(seed=seed, config=config).generate_world()

    FoodGenerator(
        rng=random.Random(seed + 1),
        config=config,
    ).populate(world=world)
    DecorationGenerator(
        rng=random.Random(seed + 2),
    ).populate(world=world)
    agents = AgentGenerator(
        rng=random.Random(seed + 3),
        config=config,
    ).populate(world=world)

    assert (world.width, world.height) == (56, 56)
    assert config.population.initial_agent_spawn_probability == 0.4
    assert config.population.initial_population_limit is None
    assert 900 <= len(agents) <= 1200
    quadrants = {
        (agent.position.x >= 28, agent.position.y >= 28)
        for agent in agents
    }
    assert len(quadrants) == 4
