from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from voxguard.database.base import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from voxguard.database.models.call import Call


class TranscriptTurn(Base):
    __tablename__ = "transcript_turns"

    __table_args__ = (
        UniqueConstraint(
            "call_id",
            "sequence",
            name="uq_call_turn_sequence",
        ),
    )

    turn_id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4,
    )

    call_id: Mapped[UUID] = mapped_column(
        ForeignKey("calls.call_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    sequence: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    speaker: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    call: Mapped["Call"] = relationship(
        back_populates="transcript_turns",
    )
