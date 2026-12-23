from app.simulation.intersection import Intersection
from app.simulation.models import Direction, SignalPhase
from app.simulation.road_network import ROAD_HALF_WIDTH, STOP_DISTANCE
from app.simulation.simulation_engine import SimulationEngine


def intersection_inputs(
    engine: SimulationEngine,
    intersection: Intersection,
) -> tuple[float, ...]:
    queues = {
        Direction.NORTH: 0,
        Direction.SOUTH: 0,
        Direction.EAST: 0,
        Direction.WEST: 0,
    }
    waiting = {SignalPhase.NORTH_SOUTH: 0.0, SignalPhase.EAST_WEST: 0.0}
    occupancy = 0
    x, y = intersection.position.x, intersection.position.y
    approach_distance = STOP_DISTANCE + 20

    for vehicle in engine.vehicles:
        dx = vehicle.position.x - x
        dy = vehicle.position.y - y
        direction = vehicle.direction
        approaching = (
            direction == Direction.NORTH
            and 0 <= dy <= approach_distance
            and abs(dx) <= ROAD_HALF_WIDTH
            or direction == Direction.SOUTH
            and -approach_distance <= dy <= 0
            and abs(dx) <= ROAD_HALF_WIDTH
            or direction == Direction.EAST
            and -approach_distance <= dx <= 0
            and abs(dy) <= ROAD_HALF_WIDTH
            or direction == Direction.WEST
            and 0 <= dx <= approach_distance
            and abs(dy) <= ROAD_HALF_WIDTH
        )
        if approaching:
            queues[direction] += 1
            axis = (
                SignalPhase.NORTH_SOUTH
                if direction in (Direction.NORTH, Direction.SOUTH)
                else SignalPhase.EAST_WEST
            )
            waiting[axis] += vehicle.wait_time
        elif abs(dx) <= 30 and abs(dy) <= 30:
            occupancy += 1

    light = intersection.traffic_light
    phase = light.phase
    return (
        min(queues[Direction.NORTH] / 10, 1.0),
        min(queues[Direction.SOUTH] / 10, 1.0),
        min(queues[Direction.EAST] / 10, 1.0),
        min(queues[Direction.WEST] / 10, 1.0),
        min(waiting[SignalPhase.NORTH_SOUTH] / 60, 1.0),
        min(waiting[SignalPhase.EAST_WEST] / 60, 1.0),
        min(occupancy / 10, 1.0),
        1.0 if phase == SignalPhase.NORTH_SOUTH else 0.0,
    )


def fitness_score(
    served_count: int,
    total_wait_time: float,
    remaining_vehicles: int,
) -> float:
    return served_count * 10.0 - total_wait_time * 2.0 - remaining_vehicles * 3.0
