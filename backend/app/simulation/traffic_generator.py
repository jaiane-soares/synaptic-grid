import random

from app.simulation.models import Direction, MotionState, TrafficScenario, Vehicle
from app.simulation.road_network import RoadNetwork, SPAWN_SPACING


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
        grid_size: int = 3,
        block_spacing: float | None = None,
    ) -> list[Vehicle]:
        count = self.SCENARIO_COUNTS[scenario]
        vehicles: list[Vehicle] = []
        spacing = block_spacing or boundary / (grid_size - 1)
        network = RoadNetwork(grid_size=grid_size, block_spacing=spacing)
        streams = [
            (direction, lane_center)
            for direction in Direction
            for lane_center in network.centers
        ]
        self._random.shuffle(streams)
        stream_loads: dict[tuple[Direction, float], int] = {}

        for index in range(count):
            direction, lane = streams[index % len(streams)]
            stream = (direction, lane)
            spawn_distance = stream_loads.get(stream, 0) * SPAWN_SPACING
            stream_loads[stream] = stream_loads.get(stream, 0) + 1
            route = network.create_route(lane, direction, self._random, spawn_distance)
            position = route[0].points[0]
            vehicles.append(
                Vehicle(
                    id=f"{self.seed}-{scenario.value}-{index}",
                    position=position,
                    direction=direction,
                    speed=self._random.uniform(6.0, 10.0),
                    route=route,
                    motion_state=MotionState.MOVING,
                )
            )

        return vehicles
