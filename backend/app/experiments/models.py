from pydantic import BaseModel, Field, field_validator

from app.simulation.models import TrafficScenario


class ExperimentCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    scenario: TrafficScenario = TrafficScenario.MODERATE
    seed: int = 1
    steps: int = Field(default=1200, ge=1, le=5000)
    step_seconds: float = Field(default=0.1, ge=0.01, le=0.5)

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Experiment name cannot be blank")
        return normalized
