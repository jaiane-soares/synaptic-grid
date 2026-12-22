import random

from app.simulation.models import Direction, Point, TrafficScenario, Vehicle


class TrafficGenerator:
    SCENARIO_COUNTS = {
        TrafficScenario.LIGHT: 9,
        TrafficScenario.MODERATE: 18,
        TrafficScenario.HEAVY: 36,
    }

    def __init__(self, seed: int = 1) -> None:
        self.seed = seed
        self._random = random.Random(seed)

    def generate(
        self,
        scenario: TrafficScenario,
        boundary: float = 200.0,
    ) -> list[Vehicle]:
        count = self.SCENARIO_COUNTS[scenario]
        vehicles: list[Vehicle] = []

        for index in range(count):
            direction = list(Direction)[self._random.randrange(len(Direction))]
            lane = self._random.choice([0.0, 50.0, 100.0, 150.0, 200.0])
            if direction in (Direction.NORTH, Direction.SOUTH):
                position = Point(
                    x=lane,
                    y=boundary if direction == Direction.NORTH else 0.0,
                )
            else:
                position = Point(
                    x=0.0 if direction == Direction.EAST else boundary,
                    y=lane,
                )

            vehicles.append(
                Vehicle(
                    id=f"{self.seed}-{scenario.value}-{index}",
                    position=position,
                    direction=direction,
                    speed=self._random.uniform(6.0, 10.0),
                )
            )

        return vehicles
