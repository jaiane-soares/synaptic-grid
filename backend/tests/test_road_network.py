from app.simulation.models import Direction, TrafficScenario
from app.simulation.road_network import RoadNetwork
from app.simulation.traffic_generator import TrafficGenerator


def test_generated_routes_stay_on_roads_and_include_real_turns() -> None:
    network = RoadNetwork()
    vehicles = TrafficGenerator(seed=7).generate(TrafficScenario.HEAVY)

    assert any(
        segment.outgoing_direction not in (None, segment.direction)
        for vehicle in vehicles
        for segment in vehicle.route
    )
    for vehicle in vehicles:
        assert vehicle.route
        assert network.is_drivable(vehicle.position)
        assert all(
            network.is_drivable(point)
            for segment in vehicle.route
            for point in segment.points
        )


def test_generated_routes_are_deterministic_for_a_seed() -> None:
    first = TrafficGenerator(seed=19).generate(TrafficScenario.MODERATE)
    second = TrafficGenerator(seed=19).generate(TrafficScenario.MODERATE)

    assert [
        (vehicle.position, vehicle.direction, vehicle.route)
        for vehicle in first
    ] == [
        (vehicle.position, vehicle.direction, vehicle.route)
        for vehicle in second
    ]


def test_lane_positions_are_separate_for_opposing_directions() -> None:
    network = RoadNetwork()
    north = network.lane_position(100.0, 100.0, Direction.NORTH)
    south = network.lane_position(100.0, 100.0, Direction.SOUTH)

    assert north.x < south.x
    assert network.is_drivable(north)
    assert network.is_drivable(south)
