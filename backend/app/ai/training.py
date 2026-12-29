import math
import pickle
import random
import threading
from copy import deepcopy
from pathlib import Path
from typing import Any

import neat

from app.ai.evaluator import create_neat_config, evaluate_genome
from app.simulation.models import TrafficScenario


BACKEND_ROOT = Path(__file__).resolve().parents[2]


class NeatTrainingService:
    def __init__(
        self,
        config_path: Path | None = None,
        best_genome_path: Path | None = None,
        evaluation_steps: int = 250,
    ) -> None:
        self.config_path = config_path or BACKEND_ROOT / "config" / "neat_config.ini"
        self.best_genome_path = best_genome_path or BACKEND_ROOT / "data" / "best_genome.pkl"
        self.evaluation_steps = evaluation_steps
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None
        self._state: dict[str, Any] = self._empty_state()
        self._best_genome: neat.DefaultGenome | None = None
        self._best_genome_id: int | None = None
        self._best_genome_generation: int | None = None

    @staticmethod
    def _empty_state() -> dict[str, Any]:
        return {
            "running": False,
            "stop_requested": False,
            "generation": 0,
            "target_generations": 0,
            "best_fitness": None,
            "mean_fitness": None,
            "species": 0,
            "population_size": 0,
            "best_genome": None,
            "best_genome_generation": None,
            "scenario": None,
            "seed": None,
            "history": [],
            "error": None,
        }

    def start(
        self,
        generations: int,
        scenario: TrafficScenario,
        seed: int,
    ) -> dict[str, Any]:
        with self._lock:
            if self._thread is not None and self._thread.is_alive():
                raise RuntimeError("NEAT training is already running")

            self._stop_event.clear()
            self._best_genome = None
            self._best_genome_id = None
            self._best_genome_generation = None
            self._state = self._empty_state()
            self._state.update(
                running=True,
                target_generations=generations,
                scenario=scenario.value,
                seed=seed,
            )
            self._thread = threading.Thread(
                target=self._train,
                args=(generations, scenario, seed),
                name="neat-training",
                daemon=True,
            )
            self._thread.start()
            return self._snapshot()

    def stop(self) -> dict[str, Any]:
        with self._lock:
            if self._state["running"]:
                self._stop_event.set()
                self._state["stop_requested"] = True
            return self._snapshot()

    def status(self) -> dict[str, Any]:
        with self._lock:
            return self._snapshot()

    def best_genome(self) -> neat.DefaultGenome | None:
        with self._lock:
            return deepcopy(self._best_genome)

    def best_genome_snapshot(self) -> tuple[neat.DefaultGenome, dict[str, Any]] | None:
        with self._lock:
            if self._best_genome is None:
                return None
            training = self._snapshot()
            return deepcopy(self._best_genome), training

    def _snapshot(self) -> dict[str, Any]:
        snapshot = self._state.copy()
        snapshot["history"] = list(self._state["history"])
        return snapshot

    def _train(
        self,
        generations: int,
        scenario: TrafficScenario,
        seed: int,
    ) -> None:
        try:
            random.seed(seed)
            config = create_neat_config(str(self.config_path))
            config.seed = seed
            population = neat.Population(config)
            best_fitness = -math.inf

            for generation in range(1, generations + 1):
                if self._stop_event.is_set():
                    break

                def evaluate_population(
                    genomes: list[tuple[int, neat.DefaultGenome]],
                    current_config: neat.Config,
                ) -> None:
                    nonlocal best_fitness
                    scores: list[float] = []
                    generation_best: tuple[int, neat.DefaultGenome] | None = None
                    for genome_id, genome in genomes:
                        genome.fitness = evaluate_genome(
                            genome,
                            current_config,
                            scenario,
                            seed,
                            steps=self.evaluation_steps,
                        )
                        scores.append(genome.fitness)
                        if genome.fitness > best_fitness:
                            best_fitness = genome.fitness
                            generation_best = (genome_id, genome)

                    generation_best_id, _ = max(
                        genomes,
                        key=lambda item: item[1].fitness
                        if item[1].fitness is not None
                        else -math.inf,
                    )
                    if generation_best is not None:
                        self._save_best_genome(
                            generation_best[1],
                            generation_best[0],
                            generation,
                        )

                    self._record_generation(
                        generation=generation,
                        scores=scores,
                        species=len(population.species.species),
                        population_size=len(genomes),
                        best_id=generation_best_id,
                        best_fitness=max(scores),
                    )

                population.run(evaluate_population, n=1)

            with self._lock:
                self._state["running"] = False
        except Exception as error:
            with self._lock:
                self._state["running"] = False
                self._state["error"] = f"{type(error).__name__}: {error}"

    def _record_generation(
        self,
        generation: int,
        scores: list[float],
        species: int,
        population_size: int,
        best_id: int,
        best_fitness: float,
    ) -> None:
        record = {
            "generation": generation,
            "best_fitness": best_fitness,
            "mean_fitness": sum(scores) / len(scores),
            "species": species,
            "population_size": population_size,
            "best_genome": best_id,
        }
        with self._lock:
            self._state["generation"] = generation
            self._state["best_fitness"] = max(
                best_fitness,
                self._state["best_fitness"]
                if self._state["best_fitness"] is not None
                else -math.inf,
            )
            self._state["mean_fitness"] = record["mean_fitness"]
            self._state["species"] = species
            self._state["population_size"] = population_size
            self._state["best_genome"] = self._best_genome_id
            self._state["history"].append(record)

    def _save_best_genome(
        self,
        genome: neat.DefaultGenome,
        genome_id: int,
        generation: int,
    ) -> None:
        self.best_genome_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = self.best_genome_path.with_suffix(
            self.best_genome_path.suffix + ".tmp"
        )
        with temporary_path.open("wb") as file:
            pickle.dump(genome, file)
        temporary_path.replace(self.best_genome_path)
        with self._lock:
            self._best_genome = deepcopy(genome)
            self._best_genome_id = genome_id
            self._best_genome_generation = generation
            self._state["best_genome"] = genome_id
            self._state["best_genome_generation"] = generation
            self._state["generation"] = max(self._state["generation"], generation)
            if genome.fitness is not None:
                self._state["best_fitness"] = max(
                    self._state["best_fitness"]
                    if self._state["best_fitness"] is not None
                    else -math.inf,
                    genome.fitness,
                )
