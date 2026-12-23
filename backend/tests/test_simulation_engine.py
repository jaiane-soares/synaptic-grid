import math

from app.main import app
from app.simulation.models import (
    Direction,
    Point,
    RouteSegment,
    SignalPhase,
    TrafficScenario,
    Vehicle,
)
from app.simulation.simulation_engine import SimulationEngine
from fastapi.testclient import TestClient


client = TestClient(app)


def test_engine_starts_pauses_and_resets() -> None:
    engine = SimulationEngine(TrafficScenario.LIGHT, seed=3)

    engine.start()
    engine.step(1.0)
    assert engine.running
    assert engine.elapsed == 1.0

    engine.pause()
    engine.step(1.0)
    assert engine.elapsed == 1.0

    engine.reset(TrafficScenario.HEAVY, seed=9)
    assert not engine.running
    assert engine.scenario == TrafficScenario.HEAVY
    assert len(engine.vehicles) == 36


def test_live_simulation_alternates_phases_when_traffic_is_clear() -> None:
    engine = SimulationEngine(TrafficScenario.LIGHT, seed=3)
    engine.vehicles = []
    engine.start()

    for _ in range(150):
        engine.step(0.1)

    assert all(
        intersection.traffic_light.phase == SignalPhase.EAST_WEST
        for row in engine.city.intersections
        for intersection in row
    )


def test_neat_evaluation_can_disable_live_fallback_signal_control() -> None:
    engine = SimulationEngine(
        TrafficScenario.LIGHT,
        seed=3,
        auto_signal_control=False,
    )
    engine.vehicles = []
    engine.start()

    for _ in range(150):
        engine.step(0.1)

    assert all(
        intersection.traffic_light.phase == SignalPhase.NORTH_SOUTH
        for row in engine.city.intersections
        for intersection in row
    )


def test_live_signal_controller_prioritizes_approaching_queue() -> None:
    engine = SimulationEngine(TrafficScenario.LIGHT, seed=3)
    light = engine.city.intersections[1][1].traffic_light
    light.elapsed = light.minimum_green
    engine.vehicles = [
        Vehicle(
            id="eastbound-queue",
            position=Point(60, 108),
            direction=Direction.EAST,
            route=[
                RouteSegment(
                    points=(Point(60, 108), Point(100, 108)),
                    direction=Direction.EAST,
                    signal_axis=SignalPhase.EAST_WEST,
                    intersection_row=1,
                    intersection_column=1,
                )
            ],
        )
    ]
    engine.start()
    engine.step(0.1)

    assert light.transitioning
    for _ in range(50):
        engine.step(0.1)
    assert light.phase == SignalPhase.EAST_WEST


def test_reset_restores_all_traffic_light_state() -> None:
    engine = SimulationEngine()
    light = engine.city.intersections[0][0].traffic_light

    light.request_phase(SignalPhase.EAST_WEST)
    light.step(8.0)
    light.step(3.0)
    light.step(2.0)
    assert light.phase == SignalPhase.EAST_WEST

    engine.reset()

    assert light.phase == SignalPhase.NORTH_SOUTH
    assert light.elapsed == 0.0
    assert light.transition_elapsed == 0.0
    assert light._transition_state is None


def test_simulation_status_endpoint() -> None:
    response = client.get("/api/simulation/status")

    assert response.status_code == 200
    assert response.json()["intersections"] == 9


def test_simulation_control_endpoints() -> None:
    started = client.post("/api/simulation/start")
    paused = client.post("/api/simulation/pause")
    sped = client.post("/api/simulation/speed?speed=2")
    reset = client.post(
        "/api/simulation/reset",
        params={"scenario": "light", "seed": 42},
    )

    assert started.json()["running"] is True
    assert paused.json()["running"] is False
    assert sped.json()["speed"] == 2.0
    assert reset.json()["scenario"] == "light"


def test_reset_with_heavy_scenario_creates_expected_count() -> None:
    response = client.post(
        "/api/simulation/reset",
        params={"scenario": "heavy", "seed": 123},
    )

    assert response.status_code == 200
    assert response.json()["vehicle_count"] == 36


def test_status_contains_real_visual_state() -> None:
    response = client.post(
        "/api/simulation/reset",
        params={"scenario": "moderate", "seed": 123},
    )

    assert response.status_code == 200
    payload = response.json()
    assert len(payload["intersectionStates"]) == 9
    assert len(payload["vehicles"]) == 18
    assert {"x", "y", "direction", "heading", "speed", "motionState"} <= set(
        payload["vehicles"][0]
    )
    assert payload["vehicle_count"] == len(payload["vehicles"])


def test_engine_advances_vehicles_along_valid_routes() -> None:
    engine = SimulationEngine(TrafficScenario.LIGHT, seed=3)
    initial_positions = {vehicle.id: vehicle.position for vehicle in engine.vehicles}
    engine.start()
    observed_turn = False

    for _ in range(400):
        engine.step(0.1)
        for vehicle in engine.vehicles:
            assert engine.road_network.is_drivable(vehicle.position)
            cardinal_distance = min(
                abs(math.atan2(math.sin(vehicle.heading - angle), math.cos(vehicle.heading - angle)))
                for angle in (0, math.pi / 2, math.pi, -math.pi / 2)
            )
            observed_turn |= cardinal_distance > 0.02

    assert any(
        vehicle.position != initial_positions[vehicle.id] for vehicle in engine.vehicles
    )
    assert observed_turn


def test_vehicle_waits_for_conflicting_movement_to_clear_intersection() -> None:
    engine = SimulationEngine(TrafficScenario.LIGHT, seed=3)
    eastbound = RouteSegment(
        points=(Point(60, 108), Point(100, 108), Point(140, 108)),
        direction=Direction.EAST,
        signal_axis=SignalPhase.EAST_WEST,
        intersection_row=1,
        intersection_column=1,
    )
    southbound = RouteSegment(
        points=(Point(100, 60), Point(100, 100), Point(100, 140)),
        direction=Direction.SOUTH,
        signal_axis=SignalPhase.NORTH_SOUTH,
        intersection_row=1,
        intersection_column=1,
    )
    entering = Vehicle(
        id="entering",
        position=Point(60, 108),
        direction=Direction.EAST,
        route=[eastbound],
    )
    occupying = Vehicle(
        id="occupying",
        position=Point(100, 90),
        direction=Direction.SOUTH,
        route=[southbound],
        segment_progress=30,
    )
    engine.vehicles = [entering, occupying]

    assert not engine._can_vehicle_move(entering, Point(70, 108), 0.0)


def test_non_conflicting_movements_can_share_an_intersection() -> None:
    engine = SimulationEngine(TrafficScenario.LIGHT, seed=3)
    eastbound = RouteSegment(
        points=(Point(60, 108), Point(100, 108), Point(140, 108)),
        direction=Direction.EAST,
        signal_axis=SignalPhase.EAST_WEST,
        intersection_row=1,
        intersection_column=1,
    )
    westbound = RouteSegment(
        points=(Point(140, 92), Point(100, 92), Point(60, 92)),
        direction=Direction.WEST,
        signal_axis=SignalPhase.EAST_WEST,
        intersection_row=1,
        intersection_column=1,
    )
    entering = Vehicle(
        id="entering",
        position=Point(60, 108),
        direction=Direction.EAST,
        route=[eastbound],
    )
    occupying = Vehicle(
        id="occupying",
        position=Point(120, 92),
        direction=Direction.WEST,
        route=[westbound],
        segment_progress=20,
    )
    engine.vehicles = [entering, occupying]

    assert engine._can_vehicle_move(entering, Point(70, 108), 0.0)


def test_moderate_traffic_keeps_moving_through_intersections() -> None:
    engine = SimulationEngine(TrafficScenario.MODERATE, seed=1)
    engine.start()

    for _ in range(1200):
        engine.step(0.1)

    assert engine.served_count >= 10
    assert all(vehicle.motion_state.value != "queued" for vehicle in engine.vehicles)


def test_step_endpoint_advances_running_simulation() -> None:
    client.post("/api/simulation/reset")
    client.post("/api/simulation/start")

    response = client.post("/api/simulation/step?dt=0.1")

    assert response.status_code == 200
    assert response.json()["elapsed"] >= 0.1
