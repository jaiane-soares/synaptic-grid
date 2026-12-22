from app.simulation.city import City
from app.simulation.models import TrafficScenario
from app.simulation.traffic_generator import TrafficGenerator
from app.simulation.vehicle import VehicleController


class SimulationEngine:
    def __init__(
        self,
        scenario: TrafficScenario = TrafficScenario.MODERATE,
        seed: int = 1,
    ) -> None:
        self.city = City()
        self.scenario = scenario
        self.seed = seed
        self.running = False
        self.speed = 1.0
        self.elapsed = 0.0
        self.served_count = 0
        self.total_wait_time = 0.0
        self.vehicles = TrafficGenerator(seed).generate(
            scenario,
            boundary=self.city.boundary,
        )

    def start(self) -> None:
        self.running = True

    def pause(self) -> None:
        self.running = False

    def set_speed(self, speed: float) -> float:
        self.speed = max(0.25, min(speed, 10.0))
        return self.speed

    def reset(
        self,
        scenario: TrafficScenario | None = None,
        seed: int | None = None,
    ) -> None:
        if scenario is not None:
            self.scenario = scenario
        if seed is not None:
            self.seed = seed

        self.running = False
        self.elapsed = 0.0
        self.served_count = 0
        self.total_wait_time = 0.0
        self.vehicles = TrafficGenerator(self.seed).generate(
            self.scenario,
            boundary=self.city.boundary,
        )
        for row in self.city.intersections:
            for intersection in row:
                intersection.traffic_light.elapsed = 0.0

    def step(self, dt: float) -> None:
        if not self.running:
            return

        scaled_dt = dt * self.speed
        self.elapsed += scaled_dt

        for row in self.city.intersections:
            for intersection in row:
                intersection.traffic_light.step(scaled_dt)

        active_vehicles = []
        for vehicle in self.vehicles:
            previous_wait = vehicle.wait_time
            for row in self.city.intersections:
                for intersection in row:
                    if (
                        abs(vehicle.position.x - intersection.position.x) < 1.0
                        and abs(vehicle.position.y - intersection.position.y) < 1.0
                    ):
                        direction = vehicle.direction
                        axis = (
                            "north-south"
                            if direction.value in ("north", "south")
                            else "east-west"
                        )
                        state = intersection.traffic_light.state_for(axis)
                        VehicleController.step(vehicle, scaled_dt, state)
                        break
                else:
                    continue
                break
            else:
                VehicleController.step(vehicle, scaled_dt)
            self.total_wait_time += vehicle.wait_time - previous_wait

            if (
                -5.0 <= vehicle.position.x <= self.city.boundary + 5.0
                and -5.0 <= vehicle.position.y <= self.city.boundary + 5.0
            ):
                active_vehicles.append(vehicle)

        self.served_count += len(self.vehicles) - len(active_vehicles)
        self.vehicles = active_vehicles

    def status(self) -> dict[str, object]:
        total_wait = sum(vehicle.wait_time for vehicle in self.vehicles)
        stopped = sum(vehicle.wait_time > 0 for vehicle in self.vehicles)
        vehicle_states = [
            {
                "id": vehicle.id,
                "x": round(vehicle.position.x, 2),
                "y": round(vehicle.position.y, 2),
                "direction": vehicle.direction.value,
                "waitTime": round(vehicle.wait_time, 2),
            }
            for vehicle in self.vehicles
        ]
        intersection_states = [
            {
                "row": intersection.row,
                "column": intersection.column,
                "x": intersection.position.x,
                "y": intersection.position.y,
                "northSouth": intersection.traffic_light.state_for("north-south").value,
                "eastWest": intersection.traffic_light.state_for("east-west").value,
            }
            for row in self.city.intersections
            for intersection in row
        ]
        return {
            "running": self.running,
            "speed": self.speed,
            "elapsed": round(self.elapsed, 2),
            "scenario": self.scenario.value,
            "seed": self.seed,
            "vehicle_count": len(self.vehicles),
            "stopped_count": stopped,
            "served_count": self.served_count,
            "total_wait_time": round(self.total_wait_time, 2),
            "average_wait": round(
                total_wait / len(self.vehicles) if self.vehicles else 0.0,
                2,
            ),
            "intersections": 9,
            "vehicles": vehicle_states,
            "intersectionStates": intersection_states,
        }
