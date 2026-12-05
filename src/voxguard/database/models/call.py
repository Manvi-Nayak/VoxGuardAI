from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from voxguard.database.base import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from voxguard.database.models.evaluation_job import EvaluationJob
    from voxguard.database.models.transcript_turn import TranscriptTurn


class Call(Base):
    __tablename__ = "calls"

    call_id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)

    agent_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
    )

    transcript_turns: Mapped[list["TranscriptTurn"]] = relationship(
        back_populates="call",
        cascade="all, delete-orphan",
        order_by="TranscriptTurn.sequence",
    )

    evaluation_jobs: Mapped[list["EvaluationJob"]] = relationship(
        back_populates="call",
        cascade="all, delete-orphan",
    )
