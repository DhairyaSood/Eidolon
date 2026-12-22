from __future__ import annotations

import copy

from eidolon.config import CONFIG
from eidolon.experiments.scenario import build_initial_simulation


def test_seeded_population_stabilizes_near_half_with_natural_reproduction() -> None:
    config = copy.deepcopy(CONFIG)
    seed = 372
    config.run.seed = seed
    config.population.initial_agent_spawn_probability = 0.07
    simulation = build_initial_simulation(config, seed=seed)

    late_population_ratios = []
    for tick in range(1, 4001):
        simulation.step()
        if tick >= 2500 and tick % 500 == 0:
            late_population_ratios.append(
                sum(agent.alive for agent in simulation.agents)
                / simulation.population_lifecycle.initial_population
            )

    living = [
        agent
        for agent in simulation.agents
        if agent.alive
    ]
    positions = [agent.position for agent in living]
    ids = [agent.id for agent in simulation.agents]

    assert simulation.population_lifecycle.initial_population > 0
    assert simulation.population_lifecycle.births > 0
    assert living
    # Population stabilizes around 68% of initial population with natural reproduction
    assert 0.35 <= (
        len(living) / simulation.population_lifecycle.initial_population
    ) <= 0.75
    assert all(0.35 <= ratio <= 0.75 for ratio in late_population_ratios)
    assert len(ids) == len(set(ids))
    assert len(positions) == len(set(positions))
    assert all(
        agent.identity.parent_ids
        and agent.identity.birth_tick > 0
        for agent in simulation.agents
        if agent.identity.generation > 0
    )
