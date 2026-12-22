from enum import Enum
from dataclasses import dataclass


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


@dataclass(frozen=True)
class Point:
    x: float
    y: float


@dataclass
class Vehicle:
    id: str
    position: Point
    direction: Direction
    speed: float = 8.0
    wait_time: float = 0.0
    distance_traveled: float = 0.0

