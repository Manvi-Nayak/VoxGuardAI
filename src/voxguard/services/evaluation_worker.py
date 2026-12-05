
import logging
from uuid import UUID

from sqlalchemy.orm import Session

from voxguard.database.connection import SessionLocal
from voxguard.database.job_repository import (
    get_job_by_id,
    list_queued_jobs,
)
from voxguard.database.models import Call
from voxguard.database.models.job_status import EvaluationJobStatus
from voxguard.database.finding_repository import save_findings
from voxguard.engine.rule_engine import RuleEngine
from voxguard.policies.registry import create_default_registry
from voxguard.schemas.transcript import (
    CallTranscript,
    Speaker,
    TranscriptTurn,
)
from voxguard.services.job_lifecycle import transition_job

logger = logging.getLogger(__name__)


def build_transcript(db: Session, call_id: UUID) -> CallTranscript:
    """Reconstruct a validated transcript from stored database records."""

    call = db.get(Call, call_id)

    if call is None:
        raise ValueError(f"Call {call_id} was not found.")

    turns = [
        TranscriptTurn(
            turn_id=turn.turn_id,
            sequence=turn.sequence,
            speaker=Speaker(turn.speaker),
            text=turn.text,
            timestamp=turn.timestamp,
        )
        for turn in call.transcript_turns
    ]

    return CallTranscript(
        call_id=call.call_id,
        agent_id=call.agent_id,
        started_at=call.started_at,
        turns=turns,
    )


def process_job(job_id: UUID) -> bool:
    """Process one queued evaluation job."""

    with SessionLocal() as db:
        try:
            job = get_job_by_id(db, job_id)

            if job is None:
                logger.error("Evaluation job %s not found.", job_id)
                return False

            if job.status != EvaluationJobStatus.QUEUED.value:
                logger.info("Skipping job %s: status is %s.", job_id, job.status)
                return False

            call_id = job.call_id

            transition_job(
                db, job_id, EvaluationJobStatus.PROCESSING
            )

            transition_job(
                db, job_id, EvaluationJobStatus.RULE_EVALUATION
            )

            transcript = build_transcript(db, call_id)

            registry = create_default_registry()
            engine = RuleEngine(registry)

            result = engine.evaluate(transcript)

            save_findings(
                db=db,
                job_id=job_id,
                call_id=call_id,
                findings=result.findings,
            )

            transition_job(
                db, job_id, EvaluationJobStatus.AGGREGATION
            )

            transition_job(
                db, job_id, EvaluationJobStatus.COMPLETED
            )

            logger.info(
                "Job %s completed. Findings: %s",
                job_id,
                len(result.findings),
            )

            return True

        except Exception as exc:
            db.rollback()
            logger.exception("Evaluation failed for job %s.", job_id)

            try:
                job = get_job_by_id(db, job_id)

                if (
                    job is not None
                    and EvaluationJobStatus(job.status)
                    in {
                        EvaluationJobStatus.PROCESSING,
                        EvaluationJobStatus.RULE_EVALUATION,
                        EvaluationJobStatus.AGGREGATION,
                    }
                ):
                    transition_job(
                        db,
                        job_id,
                        EvaluationJobStatus.FAILED,
                        error_message=str(exc)[:2000],
                    )
            except Exception:
                db.rollback()
                logger.exception(
                    "Could not update failed job status for %s.",
                    job_id,
                )

            return False


def process_queued_jobs(limit: int = 10) -> int:
    """Process a batch of queued jobs and return the success count."""

    with SessionLocal() as db:
        jobs = list_queued_jobs(db, limit=limit)
        job_ids = [job.job_id for job in jobs]

    completed = 0

    for job_id in job_ids:
        if process_job(job_id):
            completed += 1

    return completed


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    count = process_queued_jobs()

    print(f"Successfully processed {count} evaluation job(s).")
