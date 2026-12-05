from datetime import UTC, datetime
from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from voxguard.database.base import Base
from voxguard.database.models import Call
from voxguard.database.repository import (
    create_call,
    get_call_by_id,
    list_calls,
)


@pytest.fixture
def db_session():
    test_engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=test_engine)

    testing_session = sessionmaker(bind=test_engine)

    with testing_session() as session:
        yield session

    test_engine.dispose()


def make_call(agent_id: str = "agent_01") -> Call:
    return Call(
        call_id=uuid4(),
        agent_id=agent_id,
        started_at=datetime.now(UTC),
    )


def test_create_and_retrieve_call(db_session):
    call = make_call()

    create_call(db_session, call)
    db_session.commit()

    saved_call = get_call_by_id(db_session, call.call_id)

    assert saved_call is not None
    assert saved_call.call_id == call.call_id
    assert saved_call.agent_id == "agent_01"


def test_get_nonexistent_call_returns_none(db_session):
    result = get_call_by_id(db_session, uuid4())

    assert result is None


def test_list_calls_with_pagination(db_session):
    calls = [
        make_call("agent_01"),
        make_call("agent_02"),
        make_call("agent_03"),
    ]

    for call in calls:
        create_call(db_session, call)

    db_session.commit()

    first_page = list_calls(db_session, limit=2, offset=0)
    second_page = list_calls(db_session, limit=2, offset=2)

    assert len(first_page) == 2
    assert len(second_page) == 1
    assert first_page[0].call_id != second_page[0].call_id
