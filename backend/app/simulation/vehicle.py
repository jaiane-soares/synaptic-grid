from app.simulation.models import Direction, SignalState, Vehicle


class VehicleController:
    @staticmethod
    def step(
        vehicle: Vehicle,
        dt: float,
        signal_state: SignalState = SignalState.GREEN,
    ) -> None:
        if signal_state != SignalState.GREEN:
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

        vehicle.distance_traveled += distance
