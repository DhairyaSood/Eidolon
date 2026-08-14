from abc import ABC, abstractmethod

from eidolon.core.simulation import Simulation


class Renderer(ABC):
    """Minimal renderer contract used by the simulation entry point."""

    @abstractmethod
    def render(self, simulation: Simulation) -> None:
        raise NotImplementedError
