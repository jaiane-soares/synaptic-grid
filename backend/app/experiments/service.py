import json
import sqlite3
import uuid
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from app.simulation.models import TrafficScenario

BACKEND_ROOT = Path(__file__).resolve().parents[2]


class ExperimentStore:
    def __init__(self, database_path: Path | None = None) -> None:
        self.database_path = database_path or BACKEND_ROOT / "data" / "experiments.sqlite3"
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS experiments (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    scenario TEXT NOT NULL,
                    seed INTEGER NOT NULL,
                    configuration_json TEXT NOT NULL,
                    training_json TEXT NOT NULL,
                    results_json TEXT NOT NULL
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_experiments_created_at "
                "ON experiments(created_at DESC, id DESC)"
            )

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with closing(sqlite3.connect(self.database_path, timeout=5.0)) as connection:
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA busy_timeout = 5000")
            with connection:
                yield connection

    def save(
        self,
        name: str,
        scenario: TrafficScenario,
        seed: int,
        steps: int,
        step_seconds: float,
        training: dict[str, Any],
        results: list[dict[str, Any]],
    ) -> dict[str, Any]:
        experiment = {
            "id": str(uuid.uuid4()),
            "name": name,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "configuration": {
                "scenario": scenario.value,
                "seed": seed,
                "steps": steps,
                "step_seconds": step_seconds,
            },
            "training": training,
            "results": results,
        }
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO experiments (
                    id, name, created_at, scenario, seed,
                    configuration_json, training_json, results_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    experiment["id"],
                    name,
                    experiment["created_at"],
                    scenario.value,
                    seed,
                    json.dumps(experiment["configuration"], allow_nan=False),
                    json.dumps(training, allow_nan=False),
                    json.dumps(results, allow_nan=False),
                ),
            )
        return experiment

    def list(self, limit: int = 50, offset: int = 0) -> list[dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, name, created_at, configuration_json,
                       training_json, results_json
                FROM experiments
                ORDER BY created_at DESC, id DESC
                LIMIT ? OFFSET ?
                """,
                (limit, offset),
            ).fetchall()
        return [self._to_experiment(row) for row in rows]

    def get(self, experiment_id: str) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT id, name, created_at, configuration_json,
                       training_json, results_json
                FROM experiments
                WHERE id = ?
                """,
                (experiment_id,),
            ).fetchone()
        return self._to_experiment(row) if row is not None else None

    @staticmethod
    def _to_experiment(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": row["id"],
            "name": row["name"],
            "created_at": row["created_at"],
            "configuration": json.loads(row["configuration_json"]),
            "training": json.loads(row["training_json"]),
            "results": json.loads(row["results_json"]),
        }
