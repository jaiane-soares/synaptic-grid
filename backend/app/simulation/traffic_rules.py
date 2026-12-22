from app.simulation.models import Direction, SignalState
from app.simulation.traffic_light import TrafficLight


def signal_state_for_direction(
    traffic_light: TrafficLight,
    direction: Direction,
) -> SignalState:
    if direction in (Direction.NORTH, Direction.SOUTH):
        axis = "north-south"
    else:
        axis = "east-west"
    return traffic_light.state_for(axis)
