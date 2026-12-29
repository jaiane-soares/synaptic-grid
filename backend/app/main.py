from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from app.ai.evaluator import create_neat_config
from app.ai.neat_controller import NeatTrafficController
from app.ai.training import NeatTrainingService
from app.benchmarks.service import BenchmarkService
from app.experiments.models import ExperimentCreateRequest
from app.experiments.service import ExperimentStore
from app.simulation.models import TrafficScenario
from app.simulation.simulation_engine import SimulationEngine

app = FastAPI(title="NEAT City API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

simulation = SimulationEngine()
training = NeatTrainingService()
benchmarks = BenchmarkService()
experiments = ExperimentStore()


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "project": "NEAT City"}


@app.get("/api/simulation/status")
async def simulation_status() -> dict[str, object]:
    return simulation.status()


@app.post("/api/simulation/start")
async def simulation_start() -> dict[str, object]:
    simulation.start()
    return simulation.status()


@app.post("/api/simulation/pause")
async def simulation_pause() -> dict[str, object]:
    simulation.pause()
    return simulation.status()


@app.post("/api/simulation/reset")
async def simulation_reset(
    scenario: TrafficScenario = TrafficScenario.MODERATE,
    seed: int = 1,
) -> dict[str, object]:
    simulation.reset(scenario=scenario, seed=seed)
    return simulation.status()


@app.post("/api/simulation/speed")
async def simulation_speed(
    speed: float = Query(default=1.0, ge=0.25, le=10.0),
) -> dict[str, object]:
    simulation.set_speed(speed)
    return simulation.status()


@app.post("/api/simulation/step")
async def simulation_step(dt: float = Query(default=0.1, ge=0.01, le=1.0)) -> dict[str, object]:
    simulation.step(dt)
    return simulation.status()


@app.post("/api/training/start")
async def training_start(
    generations: int = Query(default=10, ge=1, le=100),
    scenario: TrafficScenario = TrafficScenario.MODERATE,
    seed: int = 1,
) -> dict[str, object]:
    try:
        return training.start(generations, scenario, seed)
    except RuntimeError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


@app.post("/api/training/stop")
async def training_stop() -> dict[str, object]:
    return training.stop()


@app.get("/api/training/status")
async def training_status() -> dict[str, object]:
    return training.status()


@app.post("/api/benchmarks/run")
def benchmark_run(
    scenario: TrafficScenario = TrafficScenario.MODERATE,
    seed: int = 1,
    steps: int = Query(default=1200, ge=1, le=5000),
    dt: float = Query(default=0.1, ge=0.01, le=0.5),
) -> dict[str, object]:
    genome = training.best_genome()
    if genome is None:
        raise HTTPException(
            status_code=409,
            detail="Train a NEAT genome before running the benchmark",
        )

    config = create_neat_config(str(training.config_path))
    controller = NeatTrafficController.from_genome(genome, config)
    return benchmarks.run(scenario, seed, steps, dt, controller)


@app.post("/api/experiments", status_code=201)
def create_experiment(request: ExperimentCreateRequest) -> dict[str, object]:
    snapshot = training.best_genome_snapshot()
    if snapshot is None:
        raise HTTPException(
            status_code=409,
            detail="Train a NEAT genome before saving an experiment",
        )

    genome, training_state = snapshot
    if training_state["best_fitness"] is None:
        raise RuntimeError("The trained genome is missing its fitness score")

    config = create_neat_config(str(training.config_path))
    controller = NeatTrafficController.from_genome(genome, config)
    benchmark_result = benchmarks.run(
        scenario=request.scenario,
        seed=request.seed,
        steps=request.steps,
        dt=request.step_seconds,
        neat_controller=controller,
    )
    training_metadata = {
        "generations": training_state["generation"],
        "target_generations": training_state["target_generations"],
        "best_fitness": training_state["best_fitness"],
        "mean_fitness": training_state["mean_fitness"],
        "genome_id": training_state["best_genome"],
        "genome_generation": training_state["best_genome_generation"],
        "training_scenario": training_state["scenario"],
        "training_seed": training_state["seed"],
    }
    return experiments.save(
        name=request.name,
        scenario=request.scenario,
        seed=request.seed,
        steps=request.steps,
        step_seconds=request.step_seconds,
        training=training_metadata,
        results=benchmark_result["results"],
    )


@app.get("/api/experiments")
def list_experiments(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> dict[str, object]:
    return {
        "experiments": experiments.list(limit=limit, offset=offset),
        "limit": limit,
        "offset": offset,
    }


@app.get("/api/experiments/{experiment_id}")
def get_experiment(experiment_id: str) -> dict[str, object]:
    experiment = experiments.get(experiment_id)
    if experiment is None:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return experiment
