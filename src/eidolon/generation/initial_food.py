from random import Random


def calculate_initial_food(
    food_capacity: float,
    initial_fill_min: float,
    initial_fill_max: float,
    rng: Random,
) -> float:

    if food_capacity < 0:
        raise ValueError(
            "food_capacity cannot be negative."
        )

    if not 0.0 <= initial_fill_min <= 1.0:
        raise ValueError(
            "initial_fill_min must be between 0 and 1."
        )

    if not 0.0 <= initial_fill_max <= 1.0:
        raise ValueError(
            "initial_fill_max must be between 0 and 1."
        )

    if initial_fill_min > initial_fill_max:
        raise ValueError(
            "initial_fill_min cannot exceed "
            "initial_fill_max."
        )

    initial_fill = rng.uniform(
        initial_fill_min,
        initial_fill_max,
    )

    return food_capacity * initial_fill