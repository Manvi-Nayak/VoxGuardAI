
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from voxguard.database.models import EvaluationFinding
from voxguard.engine.rule_engine import Finding


def save_findings(
    db: Session,
    job_id: UUID,
    call_id: UUID,
    findings: list[Finding],
) -> None:
    """Replace findings for a job within the current transaction."""

    db.execute(
        delete(EvaluationFinding).where(
            EvaluationFinding.job_id == job_id
        )
    )

    records = [
        EvaluationFinding(
            job_id=job_id,
            call_id=call_id,
            policy_id=finding.policy_id,
            category=finding.category,
            severity=finding.severity.value,
            description=finding.description,
            evidence=finding.evidence,
            turn_sequence=finding.turn_sequence,
            confidence=finding.confidence,
            status=finding.status.value
            if hasattr(finding.status, "value")
            else finding.status,
        )
        for finding in findings
    ]

    db.add_all(records)
    db.flush()


def get_findings_by_job(
    db: Session,
    job_id: UUID,
) -> list[EvaluationFinding]:
    statement = (
        select(EvaluationFinding)
        .where(EvaluationFinding.job_id == job_id)
        .order_by(EvaluationFinding.turn_sequence)
    )

    return list(db.scalars(statement).all())


def get_findings_by_call(
    db: Session,
    call_id: UUID,
) -> list[EvaluationFinding]:
    statement = (
        select(EvaluationFinding)
        .where(EvaluationFinding.call_id == call_id)
        .order_by(
            EvaluationFinding.created_at,
            EvaluationFinding.turn_sequence,
        )
    )

    return list(db.scalars(statement).all())
