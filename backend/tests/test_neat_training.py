from pathlib import Path

from app.ai.training import NeatTrainingService
from app.simulation.models import TrafficScenario


CONFIG_PATH = Path(__file__).parents[1] / "config" / "neat_config.ini"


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
    assert len(result["history"]) == 1
    assert best_genome_path.is_file()
