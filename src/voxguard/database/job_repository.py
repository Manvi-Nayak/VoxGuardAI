
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from voxguard.database.models import EvaluationJob
from voxguard.database.models.job_status import EvaluationJobStatus


def get_job_by_id(
    db: Session,
    job_id: UUID,
) -> EvaluationJob | None:
    """Retrieve an evaluation job by its ID."""

    return db.get(EvaluationJob, job_id)


def list_queued_jobs(
    db: Session,
    limit: int = 50,
) -> list[EvaluationJob]:
    """Retrieve queued jobs in creation order."""

    statement = (
        select(EvaluationJob)
        .where(EvaluationJob.status == EvaluationJobStatus.QUEUED.value)
        .order_by(
            EvaluationJob.created_at,
            EvaluationJob.job_id,
        )
        .limit(limit)
    )

    return list(db.scalars(statement).all())


def claim_next_job(
    db: Session,
) -> EvaluationJob | None:
    """
    Atomically claim the oldest eligible queued evaluation job.

    Returns the claimed job, or None if no eligible job is available.
    The attempt count is incremented exactly once during the claim.
    """

    now = datetime.now(UTC)

    candidate_job_id = (
        select(EvaluationJob.job_id)
        .where(
            EvaluationJob.status == EvaluationJobStatus.QUEUED.value,
            EvaluationJob.attempt_count < EvaluationJob.max_attempts,
        )
        .order_by(
            EvaluationJob.created_at,
            EvaluationJob.job_id,
        )
        .limit(1)
        .scalar_subquery()
    )

    statement = (
        update(EvaluationJob)
        .where(
            EvaluationJob.job_id == candidate_job_id,
            EvaluationJob.status == EvaluationJobStatus.QUEUED.value,
            EvaluationJob.attempt_count < EvaluationJob.max_attempts,
        )
        .values(
            status=EvaluationJobStatus.PROCESSING.value,
            attempt_count=EvaluationJob.attempt_count + 1,
            started_at=func.coalesce(EvaluationJob.started_at, now),
            updated_at=now,
            last_error=None,
        )
        .returning(EvaluationJob.job_id)
    )

    try:
        claimed_job_id = db.execute(statement).scalar_one_or_none()

        if claimed_job_id is None:
            db.rollback()
            return None

        db.commit()

        claimed_job = db.get(EvaluationJob, claimed_job_id)

        if claimed_job is not None:
            db.refresh(claimed_job)

        return claimed_job

    except Exception:
        db.rollback()
        raise
