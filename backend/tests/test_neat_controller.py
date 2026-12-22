from pathlib import Path

import neat
import pytest

from app.ai.evaluator import create_neat_config, evaluate_genome
from app.ai.fitness import fitness_score, intersection_inputs
from app.ai.neat_controller import NeatTrafficController
from app.simulation.models import TrafficScenario
from app.simulation.simulation_engine import SimulationEngine


CONFIG_PATH = Path(__file__).parents[1] / "config" / "neat_config.ini"


def test_config_builds_a_real_feed_forward_controller() -> None:
    config = create_neat_config(str(CONFIG_PATH))
    population = neat.Population(config)
    genome = next(iter(population.population.values()))
    controller = NeatTrafficController.from_genome(genome, config)

    phase = controller.choose_phase([0.0] * 8)

    assert phase.value in ("north-south", "east-west")


def test_controller_rejects_wrong_input_shape() -> None:
    config = create_neat_config(str(CONFIG_PATH))
    population = neat.Population(config)
    genome = next(iter(population.population.values()))
    controller = NeatTrafficController.from_genome(genome, config)

    with pytest.raises(ValueError, match="Expected 8 NEAT inputs"):
        controller.choose_phase([0.0] * 7)


def test_intersection_features_are_eight_normalized_values() -> None:
    engine = SimulationEngine(TrafficScenario.MODERATE, seed=4)
    intersection = engine.city.intersections[1][1]

    inputs = intersection_inputs(engine, intersection)

    assert len(inputs) == 8
    assert all(0.0 <= value <= 1.0 for value in inputs)


def test_fitness_rewards_service_and_penalizes_wait_and_queues() -> None:
    assert fitness_score(2, 1.0, 3) == 9.0
    assert fitness_score(3, 0.0, 0) > fitness_score(0, 0.0, 3)


def test_real_genome_evaluation_is_reproducible() -> None:
    config = create_neat_config(str(CONFIG_PATH))
    population = neat.Population(config)
    genome = next(iter(population.population.values()))

    first = evaluate_genome(
        genome, config, TrafficScenario.LIGHT, seed=21, steps=4
    )
    second = evaluate_genome(
        genome, config, TrafficScenario.LIGHT, seed=21, steps=4
    )

    assert first == second
