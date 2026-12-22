from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi import Query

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
