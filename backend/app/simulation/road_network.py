import math
import random

from app.simulation.models import (
    Direction,
    Point,
    RouteSegment,
    SignalPhase,
)

ROAD_WIDTH = 48.0
ROAD_HALF_WIDTH = ROAD_WIDTH / 2
LANE_OFFSET = 8.0
ROAD_EXTENSION = 48.0
STOP_DISTANCE = 40.0
VEHICLE_SAFE_GAP = 16.0
SPAWN_SPACING = VEHICLE_SAFE_GAP + 4
COLLISION_DISTANCE = 10.0

_VECTORS = {
    Direction.NORTH: (0.0, -1.0),
    Direction.SOUTH: (0.0, 1.0),
    Direction.EAST: (1.0, 0.0),
    Direction.WEST: (-1.0, 0.0),
}

_LANE_OFFSETS = {
    Direction.NORTH: (-LANE_OFFSET, 0.0),
    Direction.SOUTH: (LANE_OFFSET, 0.0),
    Direction.EAST: (0.0, -LANE_OFFSET),
    Direction.WEST: (0.0, LANE_OFFSET),
}

_TURNS = {
    Direction.NORTH: (Direction.WEST, Direction.EAST),
    Direction.SOUTH: (Direction.EAST, Direction.WEST),
    Direction.EAST: (Direction.NORTH, Direction.SOUTH),
    Direction.WEST: (Direction.SOUTH, Direction.NORTH),
}


class RoadNetwork:
    def __init__(self, grid_size: int = 3, block_spacing: float = 100.0) -> None:
        if grid_size < 2 or block_spacing <= 0:
            raise ValueError("Road networks need at least two intersections per axis")
        self.grid_size = grid_size
        self.block_spacing = block_spacing
        self.centers = tuple(index * block_spacing for index in range(grid_size))
        self.boundary = self.centers[-1]

    def lane_position(self, x: float, y: float, direction: Direction) -> Point:
        offset_x, offset_y = _LANE_OFFSETS[direction]
        return Point(x + offset_x, y + offset_y)

    def is_drivable(self, point: Point) -> bool:
        return any(abs(point.x - center) <= ROAD_HALF_WIDTH for center in self.centers) or any(
            abs(point.y - center) <= ROAD_HALF_WIDTH for center in self.centers
        )

    def create_route(
        self,
        lane_center: float,
        direction: Direction,
        rng: random.Random,
        spawn_distance: float = 0.0,
    ) -> list[RouteSegment]:
        current_intersection = self._entry_intersection(lane_center, direction)
        current_position = self._lane_position_along(
            current_intersection,
            direction,
            -ROAD_EXTENSION,
        )
        dx, dy = _VECTORS[direction]
        current_position = Point(
            current_position.x - dx * spawn_distance,
            current_position.y - dy * spawn_distance,
        )
        route: list[RouteSegment] = []
        max_intersections = self.grid_size * self.grid_size + self.grid_size

        for visit in range(max_intersections):
            stop_line = self._lane_position_along(
                current_intersection,
                direction,
                -STOP_DISTANCE,
            )
            self._append_line(route, current_position, stop_line, direction)
            outgoing = self._choose_outgoing(
                current_intersection,
                direction,
                rng,
                force_exit=visit >= max_intersections - 3,
            )
            exit_line = self._lane_position_along(
                current_intersection,
                outgoing,
                STOP_DISTANCE,
            )
            route.append(
                self._make_movement_segment(
                    stop_line,
                    exit_line,
                    direction,
                    outgoing,
                    current_intersection,
                )
            )
            next_intersection = self._move_intersection(current_intersection, outgoing)
            if not self._inside_network(next_intersection):
                exit_point = self._lane_position_along(
                    current_intersection,
                    outgoing,
                    ROAD_EXTENSION,
                )
                self._append_line(route, exit_line, exit_point, outgoing)
                return self._validate_route(route)

            current_intersection = next_intersection
            current_position = exit_line
            direction = outgoing

        raise RuntimeError("Unable to route vehicle to a city exit")

    def _validate_route(self, route: list[RouteSegment]) -> list[RouteSegment]:
        if not route or any(
            not self.is_drivable(point)
            for segment in route
            for point in segment.points
        ):
            raise RuntimeError("Generated vehicle route leaves the drivable road network")
        return route

    def _entry_intersection(self, lane_center: float, direction: Direction) -> Point:
        if direction == Direction.NORTH:
            return Point(lane_center, self.boundary)
        if direction == Direction.SOUTH:
            return Point(lane_center, 0.0)
        if direction == Direction.EAST:
            return Point(0.0, lane_center)
        return Point(self.boundary, lane_center)

    def _move_intersection(self, point: Point, direction: Direction) -> Point:
        dx, dy = _VECTORS[direction]
        return Point(point.x + dx * self.block_spacing, point.y + dy * self.block_spacing)

    def _inside_network(self, point: Point) -> bool:
        return 0 <= point.x <= self.boundary and 0 <= point.y <= self.boundary

    def _lane_position_along(
        self,
        intersection: Point,
        direction: Direction,
        distance: float,
    ) -> Point:
        dx, dy = _VECTORS[direction]
        return self.lane_position(
            intersection.x + dx * distance,
            intersection.y + dy * distance,
            direction,
        )

    def _choose_outgoing(
        self,
        intersection: Point,
        incoming: Direction,
        rng: random.Random,
        force_exit: bool,
    ) -> Direction:
        straight, left, right = incoming, *_TURNS[incoming]
        choices = [straight, left, right]
        if not force_exit:
            return rng.choices(choices, weights=(0.62, 0.19, 0.19), k=1)[0]

        def distance_to_exit(direction: Direction) -> float:
            next_intersection = self._move_intersection(intersection, direction)
            if not self._inside_network(next_intersection):
                return -1
            return min(
                next_intersection.x,
                next_intersection.y,
                self.boundary - next_intersection.x,
                self.boundary - next_intersection.y,
            )

        best_distance = min(distance_to_exit(choice) for choice in choices)
        candidates = [
            choice for choice in choices if distance_to_exit(choice) == best_distance
        ]
        return rng.choice(candidates)

    def _append_line(
        self,
        route: list[RouteSegment],
        start: Point,
        end: Point,
        direction: Direction,
    ) -> None:
        length = math.dist((start.x, start.y), (end.x, end.y))
        if length <= 1e-8:
            return
        samples = max(1, math.ceil(length / 4))
        points = tuple(
            Point(
                start.x + (end.x - start.x) * index / samples,
                start.y + (end.y - start.y) * index / samples,
            )
            for index in range(samples + 1)
        )
        route.append(RouteSegment(points=points, direction=direction))

    def _make_movement_segment(
        self,
        start: Point,
        end: Point,
        incoming: Direction,
        outgoing: Direction,
        intersection: Point,
    ) -> RouteSegment:
        dx_in, dy_in = _VECTORS[incoming]
        dx_out, dy_out = _VECTORS[outgoing]
        handle = ROAD_HALF_WIDTH
        control_1 = Point(start.x + dx_in * handle, start.y + dy_in * handle)
        control_2 = Point(end.x - dx_out * handle, end.y - dy_out * handle)
        samples = 24
        points = tuple(
            self._cubic_bezier(start, control_1, control_2, end, index / samples)
            for index in range(samples + 1)
        )
        return RouteSegment(
            points=points,
            direction=incoming,
            outgoing_direction=outgoing,
            signal_axis=(
                SignalPhase.NORTH_SOUTH
                if incoming in (Direction.NORTH, Direction.SOUTH)
                else SignalPhase.EAST_WEST
            ),
            intersection_row=round(intersection.y / self.block_spacing),
            intersection_column=round(intersection.x / self.block_spacing),
        )

    @staticmethod
    def _cubic_bezier(
        start: Point,
        control_1: Point,
        control_2: Point,
        end: Point,
        amount: float,
    ) -> Point:
        inverse = 1 - amount
        return Point(
            inverse**3 * start.x
            + 3 * inverse**2 * amount * control_1.x
            + 3 * inverse * amount**2 * control_2.x
            + amount**3 * end.x,
            inverse**3 * start.y
            + 3 * inverse**2 * amount * control_1.y
            + 3 * inverse * amount**2 * control_2.y
            + amount**3 * end.y,
        )
