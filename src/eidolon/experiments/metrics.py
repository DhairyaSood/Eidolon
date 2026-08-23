from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterable

from eidolon.core.simulation import Simulation
from eidolon.world.biome import Biome

MetricFunction = Callable[[Simulation], float]


@dataclass(frozen=True)
class MetricDefinition:
    identifier: str
    display_name: str
    unit: str
    calculate: MetricFunction


@dataclass(frozen=True)
class MetricSample:
    tick: int
    value: float


class MetricRegistry:
    def __init__(self, metrics: Iterable[MetricDefinition] = ()):
        self._metrics: dict[str, MetricDefinition] = {}
        for metric in metrics:
            self.register(metric)

    def register(self, metric: MetricDefinition) -> None:
        if metric.identifier in self._metrics:
            raise ValueError(f"duplicate metric identifier: {metric.identifier}")
        self._metrics[metric.identifier] = metric

    def get(self, identifier: str) -> MetricDefinition:
        try:
            return self._metrics[identifier]
        except KeyError as exc:
            raise ValueError(f"unknown metric: {identifier}") from exc

    def resolve(self, identifiers: Iterable[str]) -> tuple[MetricDefinition, ...]:
        return tuple(self.get(identifier) for identifier in identifiers)

    def identifiers(self) -> tuple[str, ...]:
        return tuple(self._metrics)


class MetricSampler:
    def __init__(
        self,
        metrics: Iterable[MetricDefinition],
        interval: int,
    ):
        if interval <= 0:
            raise ValueError("metric sampling interval must be greater than zero.")
        self.metrics = tuple(metrics)
        self.interval = interval
        self.series: dict[str, list[MetricSample]] = {
            metric.identifier: [] for metric in self.metrics
        }

    def sample(self, simulation: Simulation) -> None:
        tick = simulation.clock.tick
        for metric in self.metrics:
            value = metric.calculate(simulation)
            self.series[metric.identifier].append(
                MetricSample(tick=tick, value=float(value))
            )

    def should_sample(self, tick: int) -> bool:
        return tick % self.interval == 0

    def finalize(self, simulation: Simulation) -> None:
        tick = simulation.clock.tick
        if not self.metrics:
            return
        if not all(
            series and series[-1].tick == tick
            for series in self.series.values()
        ):
            self.sample(simulation)


def _alive_agents(simulation: Simulation):
    return [agent for agent in simulation.agents if agent.alive]


def _population(simulation: Simulation) -> float:
    return float(len(simulation.agents))


def _alive_population(simulation: Simulation) -> float:
    return float(sum(agent.alive for agent in simulation.agents))


def _average_age(simulation: Simulation) -> float:
    agents = _alive_agents(simulation)
    return sum(agent.age for agent in agents) / len(agents) if agents else 0.0


def _average_energy(simulation: Simulation) -> float:
    agents = _alive_agents(simulation)
    return sum(agent.energy for agent in agents) / len(agents) if agents else 0.0


def _average_hunger(simulation: Simulation) -> float:
    agents = _alive_agents(simulation)
    return sum(agent.hunger for agent in agents) / len(agents) if agents else 0.0


def _total_food(simulation: Simulation) -> float:
    return sum(tile.food for row in simulation.world.tiles for tile in row)


def _vegetation_coverage(simulation: Simulation) -> float:
    total = simulation.world.width * simulation.world.height
    covered = sum(
        tile.flora is not None
        for row in simulation.world.tiles
        for tile in row
    )
    return covered / total if total else 0.0


def _biome_fraction(biome: Biome) -> MetricFunction:
    def calculate(simulation: Simulation) -> float:
        total = simulation.world.width * simulation.world.height
        count = sum(
            tile.biome is biome
            for row in simulation.world.tiles
            for tile in row
        )
        return count / total if total else 0.0

    return calculate


def default_metric_registry() -> MetricRegistry:
    metrics = [
        MetricDefinition("world.width", "World Width", "tiles", lambda sim: sim.world.width),
        MetricDefinition("world.height", "World Height", "tiles", lambda sim: sim.world.height),
        MetricDefinition("world.total_food", "Total Food", "food", _total_food),
        MetricDefinition(
            "world.vegetation_coverage",
            "Vegetation Coverage",
            "fraction",
            _vegetation_coverage,
        ),
        MetricDefinition("population.total", "Total Population", "agents", _population),
        MetricDefinition("population.alive", "Alive Population", "agents", _alive_population),
        MetricDefinition(
            "population.deaths",
            "Deaths",
            "agents",
            lambda sim: _population(sim) - _alive_population(sim),
        ),
        MetricDefinition("population.average_age", "Average Age", "ticks", _average_age),
        MetricDefinition("agent.average_energy", "Average Energy", "energy", _average_energy),
        MetricDefinition("agent.average_hunger", "Average Hunger", "hunger", _average_hunger),
    ]

    for biome in Biome:
        metrics.append(
            MetricDefinition(
                f"biome.{biome.name.lower()}.fraction",
                f"{biome.name.title()} Fraction",
                "fraction",
                _biome_fraction(biome),
            )
        )

    return MetricRegistry(metrics)
