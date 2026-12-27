from typing import Any

from app.ai.fitness import fitness_score, intersection_inputs
from app.ai.neat_controller import NeatTrafficController
from app.simulation.models import SignalPhase, TrafficScenario
from app.simulation.simulation_engine import SimulationEngine

FIXED_GREEN_SECONDS = 20.0
SIGNAL_CLEARANCE_SECONDS = 5.0


class BenchmarkService:
    def run(
        self,
        scenario: TrafficScenario,
        seed: int,
        steps: int,
        dt: float,
        neat_controller: NeatTrafficController,
    ) -> dict[str, Any]:
        results = [
            self._run_strategy(
                "fixed-time",
                scenario,
                seed,
                steps,
                dt,
                neat_controller=None,
            ),
            self._run_strategy(
                "rule-based",
                scenario,
                seed,
                steps,
                dt,
                neat_controller=None,
            ),
            self._run_strategy(
                "neat",
                scenario,
                seed,
                steps,
                dt,
                neat_controller=neat_controller,
            ),
        ]
        return {
            "scenario": scenario.value,
            "seed": seed,
            "steps": steps,
            "step_seconds": dt,
            "results": results,
        }

    def _run_strategy(
        self,
        strategy: str,
        scenario: TrafficScenario,
        seed: int,
        steps: int,
        dt: float,
        neat_controller: NeatTrafficController | None,
    ) -> dict[str, int | float | str]:
        engine = SimulationEngine(
            scenario=scenario,
            seed=seed,
            auto_signal_control=strategy == "rule-based",
        )
        initial_vehicles = len(engine.vehicles)
        engine.start()

        for _ in range(steps):
            if strategy == "fixed-time":
                self._request_fixed_phases(engine)
            elif neat_controller is not None:
                self._request_neat_phases(engine, neat_controller)
            engine.step(dt)

        return {
            "strategy": strategy,
            "initial_vehicles": initial_vehicles,
            "served_count": engine.served_count,
            "remaining_vehicles": len(engine.vehicles),
            "served_percentage": round(
                engine.served_count / initial_vehicles * 100
                if initial_vehicles
                else 0.0,
                2,
            ),
            "total_wait_time": round(engine.total_wait_time, 2),
            "average_wait_per_vehicle": round(
                engine.total_wait_time / initial_vehicles
                if initial_vehicles
                else 0.0,
                2,
            ),
            "throughput_per_minute": round(
                engine.served_count / engine.elapsed * 60
                if engine.elapsed
                else 0.0,
                2,
            ),
            "fitness": round(
                fitness_score(
                    engine.served_count,
                    engine.total_wait_time,
                    len(engine.vehicles),
                ),
                2,
            ),
            "simulation_seconds": round(engine.elapsed, 2),
        }

    @staticmethod
    def _request_fixed_phases(engine: SimulationEngine) -> None:
        cycle_length = FIXED_GREEN_SECONDS + SIGNAL_CLEARANCE_SECONDS
        phase_index = int(
            (engine.elapsed + SIGNAL_CLEARANCE_SECONDS) // cycle_length
        )
        desired_phase = (
            SignalPhase.NORTH_SOUTH
            if phase_index % 2 == 0
            else SignalPhase.EAST_WEST
        )
        for row in engine.city.intersections:
            for intersection in row:
                intersection.traffic_light.request_phase(desired_phase)

    @staticmethod
    def _request_neat_phases(
        engine: SimulationEngine,
        controller: NeatTrafficController,
    ) -> None:
        for row in engine.city.intersections:
            for intersection in row:
                desired_phase = controller.choose_phase(
                    intersection_inputs(engine, intersection)
                )
                intersection.traffic_light.request_phase(desired_phase)
