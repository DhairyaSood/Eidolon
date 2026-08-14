from eidolon.world.position import Position
from eidolon.world.world import World


class FoodSystem:
    """
    Handles runtime food changes inside the world.

    Responsibilities:
    - Regenerate food produced by existing flora.
    - Allow food to be consumed without ever becoming negative.

    This class does not decide:
    - Which flora exists.
    - Where flora is generated.
    - What an agent wants to eat.
    - How much an agent needs.

    Those responsibilities belong to other systems.
    """

    def grow(
        self,
        world: World,
        delta_time: float,
    ) -> None:
        """
        Regenerate food for every food-producing tile.

        Args:
            world: The world whose flora should regenerate.
            delta_time: Amount of simulation time that has passed.

        Raises:
            ValueError: If delta_time is negative.
        """

        if delta_time < 0:
            raise ValueError(
                "delta_time cannot be negative."
            )

        if delta_time == 0:
            return

        for row in world.tiles:
            for tile in row:

                # No flora means there is nothing producing food.
                if tile.flora is None:
                    continue

                # A flora with no food capacity cannot regenerate food.
                if tile.food_capacity <= 0:
                    continue

                # A non-positive growth rate means the flora
                # currently does not regenerate food.
                if tile.food_growth_rate <= 0:
                    continue

                food_growth = (
                    tile.food_growth_rate * delta_time
                )

                tile.food = min(
                    tile.food + food_growth,
                    tile.food_capacity,
                )

    def consume(
        self,
        world: World,
        position: Position,
        amount: float,
    ) -> float:
        """
        Consume food from a tile.

        The caller requests a certain amount, but the system only
        removes the amount that actually exists.

        This means food can never become negative.

        Args:
            world: The world containing the food.
            position: Position of the food source.
            amount: Amount of food requested.

        Returns:
            The actual amount of food consumed.

        Raises:
            ValueError: If amount is negative.
        """

        if amount < 0:
            raise ValueError(
                "amount cannot be negative."
            )

        if amount == 0:
            return 0.0

        tile = world.get_tile(position)

        # A tile without flora is not a food source.
        if tile.flora is None:
            return 0.0

        # Protect the invariant that food never becomes negative,
        # even if a malformed tile somehow contains a negative value.
        available_food = max(
            0.0,
            tile.food,
        )

        consumed = min(
            amount,
            available_food,
        )

        tile.food -= consumed

        # Avoid tiny floating-point artifacts such as:
        # -0.0000000001
        if tile.food < 0:
            tile.food = 0.0

        return consumed