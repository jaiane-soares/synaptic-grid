import neat

from app.ai.fitness import fitness_score, intersection_inputs
from app.ai.neat_controller import NeatTrafficController
from app.simulation.models import SignalPhase, TrafficScenario
from app.simulation.simulation_engine import SimulationEngine


def evaluate_genome(
    genome: neat.DefaultGenome,
    config: neat.Config,
    scenario: TrafficScenario,
    seed: int,
    steps: int = 250,
    dt: float = 0.1,
) -> float:
    controller = NeatTrafficController.from_genome(genome, config)
    engine = SimulationEngine(
        scenario=scenario,
        seed=seed,
        auto_signal_control=False,
    )
    engine.start()

    for _ in range(steps):
        for row in engine.city.intersections:
            for intersection in row:
                desired_phase = controller.choose_phase(
                    intersection_inputs(engine, intersection)
                )
                intersection.traffic_light.request_phase(desired_phase)
        engine.step(dt)

    return fitness_score(
        served_count=engine.served_count,
        total_wait_time=engine.total_wait_time,
        remaining_vehicles=len(engine.vehicles),
    )


def create_neat_config(config_path: str) -> neat.Config:
    return neat.Config(
        neat.DefaultGenome,
        neat.DefaultReproduction,
        neat.DefaultSpeciesSet,
        neat.DefaultStagnation,
        config_path,
    )
