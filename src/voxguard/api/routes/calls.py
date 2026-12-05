
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.orm import Session

from voxguard.database.connection import get_db
from voxguard.schemas.call import CallIngestionResponse
from voxguard.schemas.transcript import CallTranscript
from voxguard.services.ingestion import (
    DuplicateCallError,
    ingest_call as ingest_call_service,
)
from voxguard.services.evaluation_worker import process_job

router = APIRouter(prefix="/calls", tags=["Calls"])


@router.post(
    "",
    response_model=CallIngestionResponse,
    status_code=status.HTTP_201_CREATED,
)
def ingest_call_endpoint(
    transcript: CallTranscript,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    try:
        call = ingest_call_service(db, transcript)

    except DuplicateCallError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    job_id = call.evaluation_jobs[0].job_id

    # Process the committed job after sending the response.
    background_tasks.add_task(process_job, job_id)

    return CallIngestionResponse(
        call_id=call.call_id,
        status="accepted",
        turn_count=len(call.transcript_turns),
        evaluation_job_id=job_id,
        evaluation_status="queued",
    )
