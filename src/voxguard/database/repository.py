from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from voxguard.database.models import Call


def create_call(db: Session, call: Call) -> Call:
    """Add a call to the current database transaction."""

    db.add(call)
    db.flush()

    return call


def get_call_by_id(db: Session, call_id: UUID) -> Call | None:
    """Retrieve a call using its unique ID."""

    statement = select(Call).where(Call.call_id == call_id)

    return db.scalar(statement)


def list_calls(
    db: Session,
    limit: int = 50,
    offset: int = 0,
) -> list[Call]:
    """Retrieve calls with pagination."""

    statement = (
        select(Call)
        .order_by(Call.started_at.desc(), Call.call_id.desc())
        .offset(offset)
        .limit(limit)
    )

    return list(db.scalars(statement).all())
