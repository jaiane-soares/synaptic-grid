from pathlib import Path

import neat
from fastapi.testclient import TestClient

from app.ai.evaluator import create_neat_config
from app.ai.neat_controller import NeatTrafficController
from app.ai.training import NeatTrainingService
from app.benchmarks.service import BenchmarkService
from app.simulation.models import TrafficScenario
from app.main import app

CONFIG_PATH = Path(__file__).parents[1] / "config" / "neat_config.ini"
client = TestClient(app)


def test_benchmark_compares_all_strategies_on_same_seed() -> None:
    config = create_neat_config(str(CONFIG_PATH))
    population = neat.Population(config)
    genome = next(iter(population.population.values()))
    controller = NeatTrafficController.from_genome(genome, config)
    service = BenchmarkService()

    result = service.run(
        scenario=TrafficScenario.LIGHT,
        seed=21,
        steps=10,
        dt=0.1,
        neat_controller=controller,
    )

    assert result["scenario"] == "light"
    assert result["seed"] == 21
    assert [row["strategy"] for row in result["results"]] == [
        "fixed-time",
        "rule-based",
        "neat",
    ]
    for row in result["results"]:
        assert row["initial_vehicles"] == 9
        assert row["served_count"] + row["remaining_vehicles"] == 9
        assert 0.0 <= row["served_percentage"] <= 100.0
        assert row["total_wait_time"] >= 0.0


def test_benchmark_api_requires_a_trained_genome() -> None:
    response = client.post("/api/benchmarks/run?steps=1")

    assert response.status_code == 409
    assert "Train a NEAT genome" in response.json()["detail"]


def test_benchmark_api_returns_measured_strategy_results(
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
    assert training.best_genome() is not None
    monkeypatch.setattr("app.main.training", training)

    response = client.post(
        "/api/benchmarks/run?scenario=light&seed=18&steps=1200&dt=0.1"
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["scenario"] == "light"
    assert payload["seed"] == 18
    assert len(payload["results"]) == 3
    assert all(
        result["initial_vehicles"] == 9
        and result["simulation_seconds"] == 120.0
        and result["served_count"] + result["remaining_vehicles"] == 9
        for result in payload["results"]
    )
