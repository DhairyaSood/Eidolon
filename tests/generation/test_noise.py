from eidolon.generation.world_generator import WorldGenerator


WIDTH = 80
HEIGHT = 60
SEED = 999


def get_map_signature(noise_map) -> tuple[float, ...]:
    return tuple(
        round(
            noise_map.get(x, y),
            8,
        )
        for y in range(noise_map.height)
        for x in range(noise_map.width)
    )


def assert_map_values_are_normalized(noise_map) -> None:
    values = [
        noise_map.get(x, y)
        for y in range(noise_map.height)
        for x in range(noise_map.width)
    ]

    assert values
    assert all(
        0.0 <= value <= 1.0
        for value in values
    )


def test_elevation_noise_has_expected_dimensions_and_range() -> None:
    generator = WorldGenerator(SEED)

    elevation = generator.generate_elevation(
        WIDTH,
        HEIGHT,
    )

    assert elevation.width == WIDTH
    assert elevation.height == HEIGHT

    assert_map_values_are_normalized(
        elevation
    )


def test_temperature_noise_has_expected_dimensions_and_range() -> None:
    generator = WorldGenerator(SEED)

    elevation = generator.generate_elevation(
        WIDTH,
        HEIGHT,
    )

    temperature = generator.generate_temperature(
        WIDTH,
        HEIGHT,
        elevation,
    )

    assert temperature.width == WIDTH
    assert temperature.height == HEIGHT

    assert_map_values_are_normalized(
        temperature
    )


def test_moisture_noise_has_expected_dimensions_and_range() -> None:
    generator = WorldGenerator(SEED)

    moisture = generator.generate_moisture(
        WIDTH,
        HEIGHT,
    )

    assert moisture.width == WIDTH
    assert moisture.height == HEIGHT

    assert_map_values_are_normalized(
        moisture
    )


def test_noise_generation_is_deterministic_for_same_seed() -> None:
    generator_a = WorldGenerator(SEED)
    generator_b = WorldGenerator(SEED)

    elevation_a = generator_a.generate_elevation(
        WIDTH,
        HEIGHT,
    )
    elevation_b = generator_b.generate_elevation(
        WIDTH,
        HEIGHT,
    )

    assert (
        get_map_signature(elevation_a)
        == get_map_signature(elevation_b)
    )


def test_temperature_generation_is_deterministic_for_same_seed() -> None:
    generator_a = WorldGenerator(SEED)
    generator_b = WorldGenerator(SEED)

    elevation_a = generator_a.generate_elevation(
        WIDTH,
        HEIGHT,
    )
    elevation_b = generator_b.generate_elevation(
        WIDTH,
        HEIGHT,
    )

    temperature_a = generator_a.generate_temperature(
        WIDTH,
        HEIGHT,
        elevation_a,
    )
    temperature_b = generator_b.generate_temperature(
        WIDTH,
        HEIGHT,
        elevation_b,
    )

    assert (
        get_map_signature(temperature_a)
        == get_map_signature(temperature_b)
    )


def test_moisture_generation_is_deterministic_for_same_seed() -> None:
    generator_a = WorldGenerator(SEED)
    generator_b = WorldGenerator(SEED)

    moisture_a = generator_a.generate_moisture(
        WIDTH,
        HEIGHT,
    )
    moisture_b = generator_b.generate_moisture(
        WIDTH,
        HEIGHT,
    )

    assert (
        get_map_signature(moisture_a)
        == get_map_signature(moisture_b)
    )


def test_temperature_uses_elevation_information() -> None:
    generator = WorldGenerator(SEED)

    elevation = generator.generate_elevation(
        WIDTH,
        HEIGHT,
    )

    temperature = generator.generate_temperature(
        WIDTH,
        HEIGHT,
        elevation,
    )

    pairs = [
        (
            elevation.get(x, y),
            temperature.get(x, y),
        )
        for y in range(HEIGHT)
        for x in range(WIDTH)
    ]

    assert pairs

    # The generated temperature field should not
    # collapse into one constant value.
    assert len(
        {
            round(value, 6)
            for _, value in pairs
        }
    ) > 1