from random import Random

from eidolon.generation.initial_food import (
    calculate_initial_food,
)


def main() -> None:
    rng = Random(42)

    food_capacity = 10.0
    initial_fill_min = 0.70
    initial_fill_max = 1.00

    values = []

    for _ in range(10):
        food = calculate_initial_food(
            food_capacity=food_capacity,
            initial_fill_min=initial_fill_min,
            initial_fill_max=initial_fill_max,
            rng=rng,
        )

        values.append(food)

        print(f"Initial food: {food:.3f}")

    print()
    print(f"Minimum: {min(values):.3f}")
    print(f"Maximum: {max(values):.3f}")

    assert all(
        7.0 <= food <= 10.0
        for food in values
    )


if __name__ == "__main__":
    main()