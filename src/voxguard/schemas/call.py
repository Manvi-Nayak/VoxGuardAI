from typing import Literal
from uuid import UUID

from pydantic import BaseModel


class CallIngestionResponse(BaseModel):
    call_id: UUID
    status: Literal["accepted"]
    turn_count: int
    evaluation_job_id: UUID
    evaluation_status: Literal["queued"]
