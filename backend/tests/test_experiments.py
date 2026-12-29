from pathlib import Path

from fastapi.testclient import TestClient

from app.ai.training import NeatTrainingService
from app.experiments.service import ExperimentStore
from app.main import app
from app.simulation.models import TrafficScenario

CONFIG_PATH = Path(__file__).parents[1] / "config" / "neat_config.ini"
client = TestClient(app)


def test_experiment_store_persists_records_across_instances(tmp_path: Path) -> None:
    database_path = tmp_path / "experiments.sqlite3"
    store = ExperimentStore(database_path)
    record = store.save(
        name="Moderate traffic",
        scenario=TrafficScenario.MODERATE,
        seed=17,
        steps=1200,
        step_seconds=0.1,
        training={
            "generations": 3,
            "target_generations": 5,
            "best_fitness": 42.5,
            "genome_id": 8,
        },
        results=[
            {
                "strategy": "fixed-time",
                "served_count": 4,
                "remaining_vehicles": 14,
            }
        ],
    )

    reopened_store = ExperimentStore(database_path)

    assert reopened_store.get(record["id"]) == record
    assert reopened_store.list() == [record]


def test_experiment_api_requires_a_trained_genome(
    tmp_path: Path,
    monkeypatch,
) -> None:
    monkeypatch.setattr(
        "app.main.training",
        type("TrainingWithoutGenome", (), {"best_genome_snapshot": lambda _: None})(),
    )
    monkeypatch.setattr("app.main.experiments", ExperimentStore(tmp_path / "empty.db"))

    response = client.post(
        "/api/experiments",
        json={"name": "No genome", "scenario": "light"},
    )

    assert response.status_code == 409
    assert "Train a NEAT genome" in response.json()["detail"]


def test_experiment_api_runs_and_persists_measured_benchmarks(
    tmp_path: Path,
    monkeypatch,
) -> None:
    config_path = tmp_path / "neat_config.ini"
    config_text = CONFIG_PATH.read_text(encoding="utf-8")
    config_path.write_text(
        config_text.replace("pop_size              = 150", "pop_size              = 4"),
        encoding="utf-8",
    )
    training = NeatTrainingService(
        config_path=config_path,
        best_genome_path=tmp_path / "best_genome.pkl",
        evaluation_steps=1,
    )
    training.start(1, TrafficScenario.LIGHT, seed=18)
    thread = training._thread
    assert thread is not None
    thread.join(timeout=10)
    assert not thread.is_alive()

    store = ExperimentStore(tmp_path / "experiments.sqlite3")
    monkeypatch.setattr("app.main.training", training)
    monkeypatch.setattr("app.main.experiments", store)

    response = client.post(
        "/api/experiments",
        json={
            "name": "  Reproducible light run  ",
            "scenario": "light",
            "seed": 18,
            "steps": 1200,
            "step_seconds": 0.1,
        },
    )

    assert response.status_code == 201
    created = response.json()
    assert created["name"] == "Reproducible light run"
    assert created["configuration"] == {
        "scenario": "light",
        "seed": 18,
        "steps": 1200,
        "step_seconds": 0.1,
    }
    assert created["training"]["generations"] == 1
    assert created["training"]["genome_id"] is not None
    assert created["training"]["best_fitness"] is not None
    assert len(created["results"]) == 3
    assert all(
        result["served_count"] + result["remaining_vehicles"] == 9
        for result in created["results"]
    )

    listed = client.get("/api/experiments")
    detailed = client.get(f"/api/experiments/{created['id']}")

    assert listed.status_code == 200
    assert listed.json()["experiments"] == [created]
    assert detailed.status_code == 200
    assert detailed.json() == created


def test_experiment_api_validates_name_and_returns_not_found() -> None:
    blank_name = client.post("/api/experiments", json={"name": "   "})
    missing_record = client.get("/api/experiments/not-a-uuid")

    assert blank_name.status_code == 422
    assert missing_record.status_code == 404
