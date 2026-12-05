
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from voxguard.database.connection import get_db
from voxguard.database.finding_repository import get_findings_by_call
from voxguard.database.models import Call
from voxguard.schemas.finding import FindingResponse
from voxguard.services.risk_scoring import calculate_risk

router = APIRouter(tags=["Findings"])


@router.get(
    "/calls/{call_id}/findings",
    response_model=list[FindingResponse],
)
def get_call_findings(
    call_id: UUID,
    db: Session = Depends(get_db),
):
    """Retrieve all safety findings for a call."""

    call = db.get(Call, call_id)

    if call is None:
        raise HTTPException(
            status_code=404,
            detail="Call not found.",
        )

    return get_findings_by_call(db, call_id)


@router.get("/calls/{call_id}/risk")
def get_call_risk(
    call_id: UUID,
    db: Session = Depends(get_db),
):
    """Calculate the overall safety risk score for a call."""

    call = db.get(Call, call_id)

    if call is None:
        raise HTTPException(
            status_code=404,
            detail="Call not found.",
        )

    findings = get_findings_by_call(db, call_id)
    risk = calculate_risk(findings)

    return {
        "call_id": str(call_id),
        **risk,
    }
