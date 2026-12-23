from app.simulation.models import Direction, Point, RouteSegment, SignalPhase, SignalState, Vehicle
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


def test_vehicle_waits_at_a_red_signal_segment() -> None:
    segment = RouteSegment(
        points=(Point(10, 20), Point(30, 20)),
        direction=Direction.EAST,
        outgoing_direction=Direction.EAST,
        signal_axis=SignalPhase.EAST_WEST,
        intersection_row=1,
        intersection_column=1,
    )
    vehicle = Vehicle(
        "v3",
        Point(10, 20),
        Direction.EAST,
        speed=10,
        route=[segment],
    )

    VehicleController.step(vehicle, 0.5, SignalState.RED)

    assert vehicle.position == Point(10, 20)
    assert vehicle.motion_state.value == "stopped"
    assert vehicle.wait_time == 0.5


def test_vehicle_follows_a_turn_with_a_continuous_heading() -> None:
    segment = RouteSegment(
        points=(Point(0, 0), Point(4, 0), Point(4, 4)),
        direction=Direction.EAST,
        outgoing_direction=Direction.SOUTH,
    )
    vehicle = Vehicle(
        "v4",
        Point(0, 0),
        Direction.EAST,
        speed=8,
        route=[segment],
    )

    VehicleController.step(vehicle, 0.75)

    assert vehicle.position == Point(4, 2)
    assert vehicle.heading > 0
    assert vehicle.direction == Direction.EAST

    VehicleController.step(vehicle, 0.25)

    assert vehicle.position == Point(4, 4)
    assert vehicle.direction == Direction.SOUTH


def test_vehicle_queues_when_the_lane_is_blocked() -> None:
    segment = RouteSegment(
        points=(Point(0, 0), Point(20, 0)),
        direction=Direction.EAST,
    )
    vehicle = Vehicle("v5", Point(0, 0), Direction.EAST, speed=8, route=[segment])

    VehicleController.step(vehicle, 0.5, can_move=lambda *_: False)

    assert vehicle.position == Point(0, 0)
    assert vehicle.motion_state.value == "queued"
