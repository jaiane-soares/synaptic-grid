import math
from collections.abc import Callable

from app.simulation.models import (
    Direction,
    MotionState,
    Point,
    RouteSegment,
    SignalState,
    Vehicle,
)


class VehicleController:
    @staticmethod
    def step(
        vehicle: Vehicle,
        dt: float,
        signal_state: SignalState | Callable[[RouteSegment], SignalState] = SignalState.GREEN,
        can_move: Callable[[Vehicle, Point, float], bool] | None = None,
    ) -> None:
        if vehicle.route:
            VehicleController._step_route(vehicle, dt, signal_state, can_move)
            return

        if signal_state != SignalState.GREEN:
            vehicle.motion_state = MotionState.STOPPED
            vehicle.wait_time += dt
            return

        distance = vehicle.speed * dt
        if vehicle.direction == Direction.NORTH:
            vehicle.position = type(vehicle.position)(
                x=vehicle.position.x,
                y=vehicle.position.y - distance,
            )
        elif vehicle.direction == Direction.SOUTH:
            vehicle.position = type(vehicle.position)(
                x=vehicle.position.x,
                y=vehicle.position.y + distance,
            )
        elif vehicle.direction == Direction.EAST:
            vehicle.position = type(vehicle.position)(
                x=vehicle.position.x + distance,
                y=vehicle.position.y,
            )
        else:
            vehicle.position = type(vehicle.position)(
                x=vehicle.position.x - distance,
                y=vehicle.position.y,
            )

        vehicle.heading = {
            Direction.EAST: 0.0,
            Direction.SOUTH: math.pi / 2,
            Direction.WEST: math.pi,
            Direction.NORTH: -math.pi / 2,
        }[vehicle.direction]
        vehicle.motion_state = MotionState.MOVING
        vehicle.distance_traveled += distance

    @staticmethod
    def _step_route(
        vehicle: Vehicle,
        dt: float,
        signal_state: SignalState | Callable[[RouteSegment], SignalState],
        can_move: Callable[[Vehicle, Point, float], bool] | None,
    ) -> None:
        remaining_distance = vehicle.speed * dt
        while remaining_distance > 1e-8 and vehicle.route_index < len(vehicle.route):
            segment = vehicle.route[vehicle.route_index]
            if segment.signal_axis is not None and vehicle.segment_progress <= 1e-8:
                state = signal_state(segment) if callable(signal_state) else signal_state
                if state != SignalState.GREEN:
                    vehicle.motion_state = MotionState.STOPPED
                    vehicle.wait_time += dt
                    return

            segment_remaining = segment.length - vehicle.segment_progress
            movement = min(remaining_distance, segment_remaining)
            next_progress = vehicle.segment_progress + movement
            next_position, next_heading = VehicleController._point_at_distance(
                segment,
                next_progress,
            )
            if can_move is not None and not can_move(vehicle, next_position, next_heading):
                vehicle.motion_state = MotionState.QUEUED
                vehicle.wait_time += dt
                return

            vehicle.position = next_position
            vehicle.heading = next_heading
            vehicle.distance_traveled += movement
            remaining_distance -= movement
            vehicle.segment_progress = next_progress
            vehicle.motion_state = MotionState.MOVING

            if segment.length - vehicle.segment_progress <= 1e-8:
                vehicle.position = segment.points[-1]
                vehicle.direction = segment.outgoing_direction or segment.direction
                vehicle.route_index += 1
                vehicle.segment_progress = 0.0
            else:
                vehicle.direction = segment.direction

        if vehicle.route_index >= len(vehicle.route):
            vehicle.motion_state = MotionState.STOPPED

    @staticmethod
    def _point_at_distance(segment: RouteSegment, distance: float) -> tuple[Point, float]:
        remaining = distance
        for start, end in zip(segment.points, segment.points[1:]):
            segment_length = math.dist((start.x, start.y), (end.x, end.y))
            if remaining <= segment_length or end == segment.points[-1]:
                amount = min(1.0, remaining / segment_length) if segment_length else 1.0
                return (
                    Point(
                        start.x + (end.x - start.x) * amount,
                        start.y + (end.y - start.y) * amount,
                    ),
                    math.atan2(end.y - start.y, end.x - start.x),
                )
            remaining -= segment_length
        last = segment.points[-1]
        previous = segment.points[-2]
        return last, math.atan2(last.y - previous.y, last.x - previous.x)
