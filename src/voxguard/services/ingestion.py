from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from voxguard.database.repository import (
    create_call,
    get_call_by_id,
)
from voxguard.schemas.transcript import CallTranscript

from voxguard.database.models import (
    Call,
    EvaluationJob,
    TranscriptTurn as TranscriptTurnModel,
)
from voxguard.database.models.job_status import EvaluationJobStatus


class DuplicateCallError(Exception):
    """Raised when a call ID already exists."""


def ingest_call(db: Session, transcript: CallTranscript) -> Call:
    """Validate uniqueness and persist a call with its transcript."""

    existing_call = get_call_by_id(db, transcript.call_id)

    if existing_call is not None:
        raise DuplicateCallError(f"Call {transcript.call_id} already exists.")

    call = Call(
        call_id=transcript.call_id,
        agent_id=transcript.agent_id,
        started_at=transcript.started_at,
        transcript_turns=[
            TranscriptTurnModel(
                turn_id=turn.turn_id,
                sequence=turn.sequence,
                speaker=turn.speaker.value,
                text=turn.text,
                timestamp=turn.timestamp,
            )
            for turn in transcript.turns
        ],
        evaluation_jobs=[
            EvaluationJob(
                status=EvaluationJobStatus.QUEUED.value,
            )
        ],
    )

    try:
        create_call(db, call)
        db.commit()
        db.refresh(call)

        return call

    except IntegrityError:
        db.rollback()

        # Handles a duplicate arriving concurrently.
        if get_call_by_id(db, transcript.call_id) is not None:
            raise DuplicateCallError(
                f"Call {transcript.call_id} already exists."
            ) from None

        raise

    except Exception:
        db.rollback()
        raise
