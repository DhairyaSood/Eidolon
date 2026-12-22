from dataclasses import dataclass


@dataclass(slots=True)
class PopulationLifecycle:
    initial_population: int
    births: int = 0
    deaths: int = 0
    reproduction_attempts: int = 0
    successful_matings: int = 0
    mutation_events: int = 0
