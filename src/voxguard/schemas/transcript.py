from datetime import UTC, datetime
from enum import Enum
from uuid import UUID, uuid4

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


class Speaker(str, Enum):
    CUSTOMER = "customer"
    AGENT = "agent"
    SYSTEM = "system"


class TranscriptTurn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    turn_id: UUID = Field(default_factory=uuid4)

    sequence: int = Field(ge=0)

    speaker: Speaker

    text: str = Field(min_length=1, max_length=10000)

    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))


class CallTranscript(BaseModel):
    model_config = ConfigDict(extra="forbid")

    call_id: UUID = Field(default_factory=uuid4)

    agent_id: str = Field(min_length=1, max_length=100)

    started_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    turns: list[TranscriptTurn] = Field(min_length=1, max_length=1000)

    @model_validator(mode="after")
    def validate_turn_sequence(self):

        sequences = [turn.sequence for turn in self.turns]

        if len(sequences) != len(set(sequences)):
            raise ValueError("Duplicate turn sequence")

        if sequences != sorted(sequences):
            raise ValueError("Turns must be ordered")

        return self
