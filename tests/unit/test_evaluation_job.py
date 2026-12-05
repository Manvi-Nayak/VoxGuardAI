from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from voxguard.database.base import Base
from voxguard.database.models import Call, EvaluationJob
from voxguard.database.models.job_status import EvaluationJobStatus


def test_evaluation_job_creation():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)

    testing_session = sessionmaker(bind=engine)

    with testing_session() as db:
        call = Call(
            call_id=uuid4(),
            agent_id="agent_01",
            started_at=datetime.now(UTC),
        )

        job = EvaluationJob()
        call.evaluation_jobs.append(job)

        db.add(call)
        db.commit()
        db.refresh(job)

        assert job.call_id == call.call_id
        assert job.status == EvaluationJobStatus.QUEUED.value
        assert job.attempt_count == 0
        assert job.max_attempts == 3

    engine.dispose()


def test_multiple_evaluation_jobs_for_one_call():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)

    testing_session = sessionmaker(bind=engine)

    with testing_session() as db:
        call = Call(
            call_id=uuid4(),
            agent_id="agent_01",
            started_at=datetime.now(UTC),
        )

        call.evaluation_jobs.extend([EvaluationJob(), EvaluationJob()])

        db.add(call)
        db.commit()

        assert len(call.evaluation_jobs) == 2

    engine.dispose()
