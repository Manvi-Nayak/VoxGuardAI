from datetime import UTC, datetime
from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from voxguard.database.base import Base
from voxguard.database.models import Call, EvaluationJob
from voxguard.database.models.job_status import EvaluationJobStatus
from voxguard.services.job_lifecycle import (
    InvalidJobTransitionError,
    transition_job,
)


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)

    testing_session = sessionmaker(bind=engine)

    with testing_session() as session:
        yield session

    engine.dispose()


def create_queued_job(db_session):
    call = Call(
        call_id=uuid4(),
        agent_id="agent_01",
        started_at=datetime.now(UTC),
    )

    job = EvaluationJob(
        status=EvaluationJobStatus.QUEUED.value,
    )

    call.evaluation_jobs.append(job)

    db_session.add(call)
    db_session.commit()
    db_session.refresh(job)

    return job


def test_valid_job_transition(db_session):
    job = create_queued_job(db_session)

    updated_job = transition_job(
        db_session,
        job.job_id,
        EvaluationJobStatus.PROCESSING,
    )

    assert updated_job.status == "processing"
    assert updated_job.attempt_count == 1
    assert updated_job.started_at is not None


def test_invalid_job_transition_is_rejected(db_session):
    job = create_queued_job(db_session)

    with pytest.raises(InvalidJobTransitionError):
        transition_job(
            db_session,
            job.job_id,
            EvaluationJobStatus.COMPLETED,
        )

    db_session.expire_all()

    assert job.status == "queued"


def test_failed_job_can_be_retried(db_session):
    job = create_queued_job(db_session)

    transition_job(
        db_session,
        job.job_id,
        EvaluationJobStatus.PROCESSING,
    )

    failed_job = transition_job(
        db_session,
        job.job_id,
        EvaluationJobStatus.FAILED,
        error_message="Temporary evaluation failure",
    )

    assert failed_job.status == "failed"
    assert failed_job.last_error == "Temporary evaluation failure"

    retried_job = transition_job(
        db_session,
        job.job_id,
        EvaluationJobStatus.QUEUED,
    )

    assert retried_job.status == "queued"
    assert retried_job.completed_at is None


def test_retry_limit_is_enforced(db_session):
    job = create_queued_job(db_session)

    for attempt in range(job.max_attempts):
        transition_job(
            db_session,
            job.job_id,
            EvaluationJobStatus.PROCESSING,
        )

        transition_job(
            db_session,
            job.job_id,
            EvaluationJobStatus.FAILED,
            error_message=f"Failure {attempt + 1}",
        )

        if attempt < job.max_attempts - 1:
            transition_job(
                db_session,
                job.job_id,
                EvaluationJobStatus.QUEUED,
            )

    with pytest.raises(InvalidJobTransitionError):
        transition_job(
            db_session,
            job.job_id,
            EvaluationJobStatus.QUEUED,
        )
