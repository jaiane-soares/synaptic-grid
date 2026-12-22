from app.main import app
from app.simulation.models import SignalPhase, TrafficScenario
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
    assert {"x", "y", "direction"} <= set(payload["vehicles"][0])


def test_step_endpoint_advances_running_simulation() -> None:
    client.post("/api/simulation/reset")
    client.post("/api/simulation/start")

    response = client.post("/api/simulation/step?dt=0.1")

    assert response.status_code == 200
    assert response.json()["elapsed"] >= 0.1
