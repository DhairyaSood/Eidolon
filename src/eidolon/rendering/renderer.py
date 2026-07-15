from abc import ABC, abstractmethod

from eidolon.core.simulation import Simulation


class Renderer(ABC):

    @abstractmethod
    def render(
        self,
        simulation: Simulation,
    ) -> None:
        pass