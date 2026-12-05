from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.orm import Session

from voxguard.database.job_repository import get_job_by_id
from voxguard.database.models.job_status import EvaluationJobStatus


class JobNotFoundError(Exception):
    """Raised when an evaluation job does not exist."""


class InvalidJobTransitionError(Exception):
    """Raised when a job transition is not allowed."""


ALLOWED_TRANSITIONS = {
    EvaluationJobStatus.RECEIVED: {
        EvaluationJobStatus.VALIDATED,
        EvaluationJobStatus.INVALID,
    },
    EvaluationJobStatus.VALIDATED: {
        EvaluationJobStatus.QUEUED,
        EvaluationJobStatus.INVALID,
    },
    EvaluationJobStatus.QUEUED: {
        EvaluationJobStatus.PROCESSING,
        EvaluationJobStatus.INVALID,
    },
    EvaluationJobStatus.PROCESSING: {
        EvaluationJobStatus.RULE_EVALUATION,
        EvaluationJobStatus.FAILED,
    },
    EvaluationJobStatus.RULE_EVALUATION: {
        EvaluationJobStatus.LLM_EVALUATION,
        EvaluationJobStatus.AGGREGATION,
        EvaluationJobStatus.FAILED,
    },
    EvaluationJobStatus.LLM_EVALUATION: {
        EvaluationJobStatus.AGGREGATION,
        EvaluationJobStatus.FAILED,
    },
    EvaluationJobStatus.AGGREGATION: {
        EvaluationJobStatus.COMPLETED,
        EvaluationJobStatus.PARTIAL,
        EvaluationJobStatus.REVIEW_REQUIRED,
        EvaluationJobStatus.FAILED,
    },
    EvaluationJobStatus.FAILED: {
        EvaluationJobStatus.QUEUED,
    },
}


TERMINAL_STATUSES = {
    EvaluationJobStatus.COMPLETED,
    EvaluationJobStatus.PARTIAL,
    EvaluationJobStatus.REVIEW_REQUIRED,
    EvaluationJobStatus.INVALID,
}


def transition_job(
    db: Session,
    job_id: UUID,
    new_status: EvaluationJobStatus,
    error_message: str | None = None,
):
    """Validate and persist an evaluation job state transition."""

    job = get_job_by_id(db, job_id)

    if job is None:
        raise JobNotFoundError(f"Evaluation job {job_id} was not found.")

    current_status = EvaluationJobStatus(job.status)

    allowed = ALLOWED_TRANSITIONS.get(current_status, set())

    if new_status not in allowed:
        raise InvalidJobTransitionError(
            f"Transition from {current_status.value} "
            f"to {new_status.value} is not allowed."
        )

    if new_status == EvaluationJobStatus.QUEUED:
        if job.attempt_count >= job.max_attempts:
            raise InvalidJobTransitionError("Maximum retry attempts have been reached.")

        job.completed_at = None

    if new_status == EvaluationJobStatus.PROCESSING:
        job.attempt_count += 1

        if job.started_at is None:
            job.started_at = datetime.now(UTC)

        job.last_error = None

    if new_status == EvaluationJobStatus.FAILED:
        if not error_message:
            raise InvalidJobTransitionError(
                "An error message is required when a job fails."
            )

        job.last_error = error_message

    if new_status in TERMINAL_STATUSES:
        job.completed_at = datetime.now(UTC)

    job.status = new_status.value
    job.updated_at = datetime.now(UTC)

    try:
        db.commit()
        db.refresh(job)
        return job
    except Exception:
        db.rollback()
        raise
