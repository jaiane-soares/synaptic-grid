from dataclasses import dataclass, field

from app.simulation.models import Point
from app.simulation.traffic_light import TrafficLight


@dataclass
class Intersection:
    row: int
    column: int
    position: Point
    traffic_light: TrafficLight = field(default_factory=TrafficLight)

