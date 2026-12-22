from app.simulation.models import Direction, Point, SignalState, Vehicle
from app.simulation.traffic_rules import signal_state_for_direction
from app.simulation.traffic_light import TrafficLight
from app.simulation.vehicle import VehicleController


def test_vehicle_moves_continuously_in_one_direction() -> None:
    vehicle = Vehicle("v1", Point(10, 20), Direction.EAST, speed=10)

    VehicleController.step(vehicle, 0.5, SignalState.GREEN)

    assert vehicle.position == Point(15, 20)
    assert vehicle.distance_traveled == 5


def test_vehicle_waits_when_signal_is_not_green() -> None:
    vehicle = Vehicle("v2", Point(10, 20), Direction.NORTH, speed=10)

    VehicleController.step(vehicle, 2.0, SignalState.RED)

    assert vehicle.position == Point(10, 20)
    assert vehicle.wait_time == 2.0


def test_direction_uses_the_correct_signal_axis() -> None:
    light = TrafficLight()

    assert signal_state_for_direction(light, Direction.NORTH).value == "green"
    assert signal_state_for_direction(light, Direction.WEST).value == "red"
