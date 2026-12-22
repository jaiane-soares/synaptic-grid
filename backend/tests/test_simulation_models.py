from app.simulation.models import Direction, Point, TrafficScenario, Vehicle


def test_vehicle_starts_with_expected_movement_state() -> None:
    vehicle = Vehicle(
        id="vehicle-1",
        position=Point(x=0, y=100),
        direction=Direction.EAST,
    )

    assert vehicle.speed == 8.0
    assert vehicle.wait_time == 0.0
    assert vehicle.distance_traveled == 0.0


def test_traffic_scenarios_are_available() -> None:
    assert TrafficScenario.LIGHT.value == "light"
    assert TrafficScenario.MODERATE.value == "moderate"
    assert TrafficScenario.HEAVY.value == "heavy"
