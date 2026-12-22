from app.simulation.intersection import Intersection
from app.simulation.models import Point


class City:
    def __init__(self, grid_size: int = 3, block_spacing: float = 100.0) -> None:
        self.grid_size = grid_size
        self.block_spacing = block_spacing
        self.intersections = [
            [
                Intersection(
                    row=row,
                    column=column,
                    position=Point(
                        x=column * block_spacing,
                        y=row * block_spacing,
                    ),
                )
                for column in range(grid_size)
            ]
            for row in range(grid_size)
        ]

    @property
    def boundary(self) -> float:
        return (self.grid_size - 1) * self.block_spacing
