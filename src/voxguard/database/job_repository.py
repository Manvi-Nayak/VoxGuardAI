from uuid import UUID

from sqlalchemy import select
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
