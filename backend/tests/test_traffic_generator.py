from app.simulation.models import TrafficScenario
from app.simulation.road_network import RoadNetwork
from app.simulation.traffic_generator import TrafficGenerator


def test_scenario_controls_vehicle_count() -> None:
    generator = TrafficGenerator(seed=42)

    assert len(generator.generate(TrafficScenario.LIGHT)) == 9
    assert len(generator.generate(TrafficScenario.MODERATE)) == 18
    assert len(generator.generate(TrafficScenario.HEAVY)) == 36


def test_seed_reproduces_the_same_traffic() -> None:
    first = TrafficGenerator(seed=7).generate(TrafficScenario.MODERATE)
    second = TrafficGenerator(seed=7).generate(TrafficScenario.MODERATE)

    assert [(v.position, v.direction, v.speed) for v in first] == [
        (v.position, v.direction, v.speed) for v in second
    ]


def test_vehicles_spawn_on_rendered_road_centerlines() -> None:
    network = RoadNetwork()
    vehicles = TrafficGenerator(seed=7).generate(TrafficScenario.HEAVY)

    for vehicle in vehicles:
        assert network.is_drivable(vehicle.position)
