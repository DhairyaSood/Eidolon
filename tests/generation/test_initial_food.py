from random import Random

import pytest

from eidolon.generation.initial_food import (
    calculate_initial_food,
)


def test_initial_food_stays_within_requested_fill_range() -> None:
    rng = Random(42)

    values = [
        calculate_initial_food(
            food_capacity=10.0,
            initial_fill_min=0.70,
            initial_fill_max=1.00,
            rng=rng,
        )
        for _ in range(100)
    ]

    assert all(
        7.0 <= food <= 10.0
        for food in values
    )


def test_initial_food_rejects_negative_capacity() -> None:
    with pytest.raises(
        ValueError,
        match="food_capacity",
    ):
        calculate_initial_food(
            food_capacity=-1.0,
            initial_fill_min=0.5,
            initial_fill_max=1.0,
            rng=Random(1),
        )


def test_initial_food_rejects_invalid_minimum() -> None:
    with pytest.raises(
        ValueError,
        match="initial_fill_min",
    ):
        calculate_initial_food(
            food_capacity=10.0,
            initial_fill_min=-0.1,
            initial_fill_max=1.0,
            rng=Random(1),
        )


def test_initial_food_rejects_invalid_maximum() -> None:
    with pytest.raises(
        ValueError,
        match="initial_fill_max",
    ):
        calculate_initial_food(
            food_capacity=10.0,
            initial_fill_min=0.0,
            initial_fill_max=1.1,
            rng=Random(1),
        )


def test_initial_food_rejects_reversed_range() -> None:
    with pytest.raises(
        ValueError,
        match="cannot exceed",
    ):
        calculate_initial_food(
            food_capacity=10.0,
            initial_fill_min=0.9,
            initial_fill_max=0.5,
            rng=Random(1),
        )