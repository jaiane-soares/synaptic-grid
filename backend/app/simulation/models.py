import math
from enum import Enum
from dataclasses import dataclass, field


class Direction(str, Enum):
    NORTH = "north"
    SOUTH = "south"
    EAST = "east"
    WEST = "west"


class TrafficScenario(str, Enum):
    LIGHT = "light"
    MODERATE = "moderate"
    HEAVY = "heavy"


class SignalState(str, Enum):
    RED = "red"
    YELLOW = "yellow"
    GREEN = "green"


class SignalPhase(str, Enum):
    NORTH_SOUTH = "north-south"
    EAST_WEST = "east-west"


class MotionState(str, Enum):
    MOVING = "moving"
    STOPPED = "stopped"
    QUEUED = "queued"


@dataclass(frozen=True)
class Point:
    x: float
    y: float


@dataclass(frozen=True)
class RouteSegment:
    points: tuple[Point, ...]
    direction: Direction
    outgoing_direction: Direction | None = None
    signal_axis: SignalPhase | None = None
    intersection_row: int | None = None
    intersection_column: int | None = None
    length: float = field(init=False)

    def __post_init__(self) -> None:
        if len(self.points) < 2:
            raise ValueError("A route segment needs at least two points")
        object.__setattr__(
            self,
            "length",
            sum(
                math.dist((start.x, start.y), (end.x, end.y))
                for start, end in zip(self.points, self.points[1:])
            ),
        )


@dataclass
class Vehicle:
    id: str
    position: Point
    direction: Direction
    speed: float = 8.0
    wait_time: float = 0.0
    distance_traveled: float = 0.0
    route: list[RouteSegment] = field(default_factory=list)
    route_index: int = 0
    segment_progress: float = 0.0
    motion_state: MotionState = MotionState.MOVING
    heading: float = field(init=False)

    def __post_init__(self) -> None:
        self.heading = {
            Direction.EAST: 0.0,
            Direction.SOUTH: math.pi / 2,
            Direction.WEST: math.pi,
            Direction.NORTH: -math.pi / 2,
        }[self.direction]

