from collections.abc import Sequence

import neat

from app.simulation.models import SignalPhase


class NeatTrafficController:
    def __init__(self, network: neat.nn.FeedForwardNetwork) -> None:
        self.network = network

    @classmethod
    def from_genome(
        cls,
        genome: neat.DefaultGenome,
        config: neat.Config,
    ) -> "NeatTrafficController":
        return cls(neat.nn.FeedForwardNetwork.create(genome, config))

    def choose_phase(self, inputs: Sequence[float]) -> SignalPhase:
        if len(inputs) != 8:
            raise ValueError(f"Expected 8 NEAT inputs, received {len(inputs)}")

        outputs = self.network.activate(inputs)
        if len(outputs) != 2:
            raise RuntimeError(f"Expected 2 NEAT outputs, received {len(outputs)}")

        return (
            SignalPhase.NORTH_SOUTH
            if outputs[0] >= outputs[1]
            else SignalPhase.EAST_WEST
        )
