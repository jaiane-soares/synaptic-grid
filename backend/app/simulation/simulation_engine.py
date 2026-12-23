import math

from app.simulation.city import City
from app.simulation.models import (
    Direction,
    MotionState,
    Point,
    RouteSegment,
    SignalPhase,
    SignalState,
    TrafficScenario,
    Vehicle,
)
from app.simulation.traffic_generator import TrafficGenerator
from app.simulation.vehicle import VehicleController
from app.simulation.road_network import (
    COLLISION_DISTANCE,
    LANE_OFFSET,
    ROAD_HALF_WIDTH,
    STOP_DISTANCE,
    VEHICLE_SAFE_GAP,
    RoadNetwork,
)


class SimulationEngine:
    def __init__(
        self,
        scenario: TrafficScenario = TrafficScenario.MODERATE,
        seed: int = 1,
        auto_signal_control: bool = True,
    ) -> None:
        self.city = City()
        self.road_network = RoadNetwork(
            grid_size=self.city.grid_size,
            block_spacing=self.city.block_spacing,
        )
        self.scenario = scenario
        self.seed = seed
        self.auto_signal_control = auto_signal_control
        self.running = False
        self.speed = 1.0
        self.elapsed = 0.0
        self.served_count = 0
        self.total_wait_time = 0.0
        self.vehicles = self._generate_vehicles()

    def _generate_vehicles(self) -> list[Vehicle]:
        return TrafficGenerator(self.seed).generate(
            self.scenario,
            boundary=self.city.boundary,
            grid_size=self.city.grid_size,
            block_spacing=self.city.block_spacing,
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
        self.vehicles = self._generate_vehicles()
        for row in self.city.intersections:
            for intersection in row:
                intersection.traffic_light.reset()

    def step(self, dt: float) -> None:
        if not self.running:
            return

        scaled_dt = dt * self.speed
        self.elapsed += scaled_dt

        if self.auto_signal_control:
            self._request_live_signal_phases()
        for row in self.city.intersections:
            for intersection in row:
                intersection.traffic_light.step(scaled_dt)

        active_vehicles = []
        for vehicle in self.vehicles:
            previous_wait = vehicle.wait_time
            VehicleController.step(
                vehicle,
                scaled_dt,
                self._signal_state_for_segment,
                self._can_vehicle_move,
            )
            self.total_wait_time += vehicle.wait_time - previous_wait

            if vehicle.route_index < len(vehicle.route):
                active_vehicles.append(vehicle)
            else:
                self.served_count += 1

        self.vehicles = active_vehicles

    def _request_live_signal_phases(self) -> None:
        for row in self.city.intersections:
            for intersection in row:
                light = intersection.traffic_light
                if light.transitioning or light.elapsed < light.minimum_green:
                    continue

                queues = self._approaching_vehicle_counts(intersection.row, intersection.column)
                current_count = queues[light.phase]
                opposing_phase = (
                    SignalPhase.EAST_WEST
                    if light.phase == SignalPhase.NORTH_SOUTH
                    else SignalPhase.NORTH_SOUTH
                )
                opposing_count = queues[opposing_phase]
                if (
                    light.elapsed >= light.maximum_green
                    or opposing_count >= current_count
                ):
                    light.request_phase(opposing_phase)

    def _approaching_vehicle_counts(
        self,
        row: int,
        column: int,
    ) -> dict[SignalPhase, int]:
        intersection = self.city.intersections[row][column]
        queues = {
            SignalPhase.NORTH_SOUTH: 0,
            SignalPhase.EAST_WEST: 0,
        }
        for vehicle in self.vehicles:
            if not vehicle.route or vehicle.route_index >= len(vehicle.route):
                continue

            segment_index = vehicle.route_index
            segment = vehicle.route[segment_index]
            if segment.signal_axis is not None:
                if vehicle.segment_progress > 1e-8:
                    continue
            else:
                segment_index += 1
                if segment_index >= len(vehicle.route):
                    continue
                segment = vehicle.route[segment_index]

            if (
                segment.signal_axis is None
                or segment.intersection_row != row
                or segment.intersection_column != column
            ):
                continue

            dx = vehicle.position.x - intersection.position.x
            dy = vehicle.position.y - intersection.position.y
            if segment.direction in (Direction.NORTH, Direction.SOUTH):
                distance = dy if segment.direction == Direction.NORTH else -dy
                lateral_distance = abs(dx)
            else:
                distance = -dx if segment.direction == Direction.EAST else dx
                lateral_distance = abs(dy)
            if 0 <= distance <= STOP_DISTANCE + 20 and lateral_distance <= ROAD_HALF_WIDTH:
                queues[segment.signal_axis] += 1
        return queues

    def _signal_state_for_segment(self, segment: RouteSegment) -> SignalState:
        if (
            segment.signal_axis is None
            or segment.intersection_row is None
            or segment.intersection_column is None
        ):
            return SignalState.GREEN
        intersection = self.city.intersections[segment.intersection_row][
            segment.intersection_column
        ]
        return intersection.traffic_light.state_for(segment.signal_axis.value)

    def _can_vehicle_move(
        self,
        vehicle: Vehicle,
        candidate: Point,
        heading: float,
    ) -> bool:
        forward_x = math.cos(heading)
        forward_y = math.sin(heading)
        segment = (
            vehicle.route[vehicle.route_index]
            if vehicle.route_index < len(vehicle.route)
            else None
        )
        for other in self.vehicles:
            if other.id == vehicle.id:
                continue

            if segment is not None and segment.signal_axis is not None:
                other_segment = (
                    other.route[other.route_index]
                    if other.route_index < len(other.route)
                    else None
                )
                if (
                    other.segment_progress > 1e-8
                    and other_segment is not None
                    and other_segment.signal_axis is not None
                    and segment.intersection_row == other_segment.intersection_row
                    and segment.intersection_column == other_segment.intersection_column
                    and self._movement_paths_conflict(segment, other_segment)
                ):
                    return False

            if math.cos(other.heading - heading) < 0.75:
                continue
            delta_x = other.position.x - candidate.x
            delta_y = other.position.y - candidate.y
            forward_gap = delta_x * forward_x + delta_y * forward_y
            lateral_gap = abs(-delta_x * forward_y + delta_y * forward_x)
            if 0 < forward_gap < VEHICLE_SAFE_GAP and lateral_gap < LANE_OFFSET * 0.75:
                return False
        return True

    @staticmethod
    def _movement_paths_conflict(
        first: RouteSegment,
        second: RouteSegment,
    ) -> bool:
        return any(
            math.dist((first_point.x, first_point.y), (second_point.x, second_point.y))
            < COLLISION_DISTANCE
            for first_point in first.points
            for second_point in second.points
        )

    def status(self) -> dict[str, object]:
        total_wait = sum(vehicle.wait_time for vehicle in self.vehicles)
        stopped = sum(
            vehicle.motion_state != MotionState.MOVING for vehicle in self.vehicles
        )
        vehicle_states = [
            {
                "id": vehicle.id,
                "x": round(vehicle.position.x, 2),
                "y": round(vehicle.position.y, 2),
                "direction": vehicle.direction.value,
                "waitTime": round(vehicle.wait_time, 2),
                "heading": round(vehicle.heading, 5),
                "speed": vehicle.speed if vehicle.motion_state == MotionState.MOVING else 0.0,
                "motionState": vehicle.motion_state.value,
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
            "intersections": sum(len(row) for row in self.city.intersections),
            "vehicles": vehicle_states,
            "intersectionStates": intersection_states,
        }
