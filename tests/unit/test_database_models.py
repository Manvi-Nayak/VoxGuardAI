from datetime import UTC, datetime
from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from voxguard.database.base import Base
from voxguard.database.models import Call, TranscriptTurn


@pytest.fixture
def db_session():
    test_engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(bind=test_engine)

    TestingSession = sessionmaker(bind=test_engine)

    with TestingSession() as session:
        yield session

    test_engine.dispose()


def test_call_and_transcript_relationship(db_session):
    call = Call(
        call_id=uuid4(),
        agent_id="agent_01",
        started_at=datetime.now(UTC),
    )

    first_turn = TranscriptTurn(
        turn_id=uuid4(),
        sequence=1,
        speaker="customer",
        text="Hello",
        timestamp=datetime.now(UTC),
    )

    second_turn = TranscriptTurn(
        turn_id=uuid4(),
        sequence=2,
        speaker="agent",
        text="Hello! How can I help?",
        timestamp=datetime.now(UTC),
    )

    call.transcript_turns.extend([first_turn, second_turn])

    db_session.add(call)
    db_session.commit()

    saved_call = db_session.get(Call, call.call_id)

    assert saved_call is not None
    assert len(saved_call.transcript_turns) == 2
    assert saved_call.transcript_turns[0].sequence == 1


def test_duplicate_turn_sequence_is_rejected(db_session):
    call = Call(
        call_id=uuid4(),
        agent_id="agent_01",
        started_at=datetime.now(UTC),
    )

    db_session.add(call)
    db_session.commit()

    first_turn = TranscriptTurn(
        turn_id=uuid4(),
        call_id=call.call_id,
        sequence=1,
        speaker="customer",
        text="First message",
        timestamp=datetime.now(UTC),
    )

    duplicate_turn = TranscriptTurn(
        turn_id=uuid4(),
        call_id=call.call_id,
        sequence=1,
        speaker="agent",
        text="Duplicate sequence",
        timestamp=datetime.now(UTC),
    )

    db_session.add_all([first_turn, duplicate_turn])

    with pytest.raises(IntegrityError):
        db_session.commit()

    db_session.rollback()
