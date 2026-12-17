from __future__ import annotations

from dataclasses import dataclass

from eidolon.agents.sex import Sex


@dataclass(frozen=True, slots=True)
class Phenotype:
    """Immutable biological characteristics of an individual.

    Phenotype contains stable biological characteristics rather than
    transient physiological state.

    The initial implementation intentionally contains only traits that
    already have a clear causal path into the current simulation.
    """

    vision_radius: int
    metabolic_rate: float = 1.0
    feeding_efficiency: float = 1.0
    sex: Sex = Sex.FEMALE

    def __post_init__(self) -> None:
        if not isinstance(self.sex, Sex):
            raise TypeError("sex must be a Sex.")

        if (
            isinstance(self.vision_radius, bool)
            or not isinstance(self.vision_radius, int)
        ):
            raise TypeError(
                "vision_radius must be an integer."
            )

        if self.vision_radius <= 0:
            raise ValueError(
                "vision_radius must be greater than zero."
            )

        if self.metabolic_rate <= 0.0:
            raise ValueError(
                "metabolic_rate must be greater than zero."
            )

        if self.feeding_efficiency <= 0.0:
            raise ValueError(
                "feeding_efficiency must be greater than zero."
            )

    def with_values(
        self,
        *,
        vision_radius: int | None = None,
        metabolic_rate: float | None = None,
        feeding_efficiency: float | None = None,
        sex: Sex | None = None,
    ) -> Phenotype:
        """Return a new phenotype with selected values replaced.

        This method deliberately returns a new object rather than
        mutating the existing phenotype. It gives future inheritance
        and mutation systems a safe construction primitive.
        """

        return Phenotype(
            vision_radius=(
                self.vision_radius
                if vision_radius is None
                else vision_radius
            ),
            metabolic_rate=(
                self.metabolic_rate
                if metabolic_rate is None
                else metabolic_rate
            ),
            feeding_efficiency=(
                self.feeding_efficiency
                if feeding_efficiency is None
                else feeding_efficiency
            ),
            sex=self.sex if sex is None else sex,
        )
