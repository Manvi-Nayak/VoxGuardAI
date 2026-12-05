
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class FindingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    finding_id: UUID
    job_id: UUID
    call_id: UUID
    policy_id: str
    category: str
    severity: str
    description: str
    evidence: str
    turn_sequence: int
    confidence: float
    status: str
    created_at: datetime
