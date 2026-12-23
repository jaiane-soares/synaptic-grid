from app.simulation.models import SignalPhase, SignalState


class TrafficLight:
    def __init__(
        self,
        minimum_green: float = 8.0,
        yellow_time: float = 3.0,
        safety_time: float = 2.0,
        maximum_green: float = 20.0,
    ) -> None:
        self.phase = SignalPhase.NORTH_SOUTH
        self.minimum_green = minimum_green
        self.maximum_green = maximum_green
        self.yellow_time = yellow_time
        self.safety_time = safety_time
        self.elapsed = 0.0
        self.transition_elapsed = 0.0
        self._desired_phase = SignalPhase.NORTH_SOUTH
        self._transition_state: str | None = None

    @property
    def transitioning(self) -> bool:
        return self._transition_state is not None

    def request_phase(self, desired_phase: SignalPhase) -> None:
        self._desired_phase = desired_phase

    def reset(self) -> None:
        self.phase = SignalPhase.NORTH_SOUTH
        self.elapsed = 0.0
        self.transition_elapsed = 0.0
        self._desired_phase = SignalPhase.NORTH_SOUTH
        self._transition_state = None

    def step(self, dt: float) -> None:
        if self._transition_state is not None:
            self.transition_elapsed += dt
            if self._transition_state == "yellow":
                if self.transition_elapsed >= self.yellow_time:
                    self._transition_state = "safety"
                    self.transition_elapsed = 0.0
            elif self.transition_elapsed >= self.safety_time:
                self.phase = self._desired_phase
                self.elapsed = 0.0
                self.transition_elapsed = 0.0
                self._transition_state = None
            return

        self.elapsed += dt
        if (
            self.elapsed >= self.minimum_green
            and self._desired_phase != self.phase
        ):
            self._transition_state = "yellow"
            self.transition_elapsed = 0.0

    def state_for(self, direction_axis: str) -> SignalState:
        if self._transition_state is not None:
            if direction_axis == self.phase.value:
                return (
                    SignalState.YELLOW
                    if self._transition_state == "yellow"
                    else SignalState.RED
                )
            return SignalState.RED

        active_axis = self.phase.value
        return SignalState.GREEN if direction_axis == active_axis else SignalState.RED

