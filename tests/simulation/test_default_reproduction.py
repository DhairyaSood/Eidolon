from __future__ import annotations

import copy

from eidolon.config import CONFIG
from eidolon.experiments.scenario import build_initial_simulation


def test_default_seeded_world_reproduces_without_forced_pairs() -> None:
    config = copy.deepcopy(CONFIG)
    seed = config.run.seed
    simulation = build_initial_simulation(config, seed=seed)

    for _ in range(500):
        simulation.step()

    living = [
        agent
        for agent in simulation.agents
        if agent.alive
    ]
    positions = [agent.position for agent in living]
    ids = [agent.id for agent in simulation.agents]

    assert simulation.population_lifecycle.initial_population > 0
    assert simulation.population_lifecycle.births > 0
    assert len(ids) == len(set(ids))
    assert len(positions) == len(set(positions))
    assert all(
        agent.identity.parent_ids
        and agent.identity.birth_tick > 0
        for agent in simulation.agents
        if agent.identity.generation > 0
    )
