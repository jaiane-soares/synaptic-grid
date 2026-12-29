from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.ai.training import NeatTrainingService
from app.simulation.models import TrafficScenario


CONFIG_PATH = Path(__file__).parents[1] / "config" / "neat_config.ini"
client = TestClient(app)


def test_training_runs_a_generation_and_saves_best_genome(tmp_path: Path) -> None:
    config_path = tmp_path / "neat_config.ini"
    config_text = CONFIG_PATH.read_text(encoding="utf-8")
    config_path.write_text(
        config_text.replace("pop_size              = 150", "pop_size              = 4"),
        encoding="utf-8",
    )
    best_genome_path = tmp_path / "output" / "best_genome.pkl"
    service = NeatTrainingService(
        config_path=config_path,
        best_genome_path=best_genome_path,
        evaluation_steps=2,
    )

    started = service.start(1, TrafficScenario.LIGHT, seed=18)
    thread = service._thread
    assert thread is not None
    thread.join(timeout=10)

    result = service.status()
    assert started["running"] is True
    assert result["running"] is False
    assert result["error"] is None
    assert result["generation"] == 1
    assert result["population_size"] == 4
    assert result["best_genome"] is not None
    assert result["best_genome_generation"] == 1
    assert len(result["history"]) == 1
    assert best_genome_path.is_file()
    snapshot = service.best_genome_snapshot()
    assert snapshot is not None
    assert snapshot[1]["best_genome"] == result["best_genome"]


def test_training_api_starts_and_reports_a_real_generation(
    tmp_path: Path,
    monkeypatch,
) -> None:
    config_path = tmp_path / "neat_config.ini"
    config_text = CONFIG_PATH.read_text(encoding="utf-8")
    config_path.write_text(
        config_text.replace("pop_size              = 150", "pop_size              = 4"),
        encoding="utf-8",
    )
    service = NeatTrainingService(
        config_path=config_path,
        best_genome_path=tmp_path / "best_genome.pkl",
        evaluation_steps=1,
    )
    monkeypatch.setattr("app.main.training", service)

    started = client.post(
        "/api/training/start",
        params={"generations": 1, "scenario": "light", "seed": 12},
    )
    thread = service._thread
    assert thread is not None
    thread.join(timeout=10)
    status = client.get("/api/training/status")
    stopped = client.post("/api/training/stop")

    assert started.status_code == 200
    assert started.json()["target_generations"] == 1
    assert status.json()["running"] is False
    assert status.json()["generation"] == 1
    assert status.json()["error"] is None
    assert stopped.status_code == 200


def test_training_api_rejects_invalid_generation_count() -> None:
    response = client.post("/api/training/start?generations=0")

    assert response.status_code == 422
