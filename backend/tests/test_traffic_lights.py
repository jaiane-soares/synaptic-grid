from app.simulation.city import City
from app.simulation.models import SignalPhase
from app.simulation.traffic_light import TrafficLight


def test_city_contains_nine_intersections() -> None:
    city = City()

    assert len(city.intersections) == 3
    assert sum(len(row) for row in city.intersections) == 9


def test_traffic_light_requires_safe_transition() -> None:
    light = TrafficLight(minimum_green=5.0, yellow_time=2.0, safety_time=1.0)
    light.request_phase(SignalPhase.EAST_WEST)

    light.step(5.0)
    assert light._transition_state == "yellow"

    light.step(2.0)
    assert light._transition_state == "safety"

    light.step(1.0)
    assert light.phase == SignalPhase.EAST_WEST
