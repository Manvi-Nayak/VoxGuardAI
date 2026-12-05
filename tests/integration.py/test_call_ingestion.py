from uuid import uuid4, UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from voxguard.database.base import Base
from voxguard.database.connection import get_db
from voxguard.database.models import Call
from voxguard.main import app
from voxguard.database.models import Call, EvaluationJob


@pytest.fixture
def client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=test_engine)

    testing_session = sessionmaker(bind=test_engine)

    def override_get_db():
        with testing_session() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.pop(get_db, None)
    test_engine.dispose()


def make_payload(call_id=None):
    return {
        "call_id": str(call_id or uuid4()),
        "agent_id": "support_agent_01",
        "started_at": "2026-12-05T09:30:00Z",
        "turns": [
            {
                "sequence": 1,
                "speaker": "customer",
                "text": "Hello, I need help.",
            },
            {
                "sequence": 2,
                "speaker": "agent",
                "text": "Sure, how can I help?",
            },
        ],
    }


def test_successful_call_ingestion(client):
    payload = make_payload()

    response = client.post("/api/v1/calls", json=payload)

    assert response.status_code == 201
    assert response.json()["status"] == "accepted"
    assert response.json()["turn_count"] == 2
    assert response.json()["call_id"] == payload["call_id"]
    assert response.json()["evaluation_status"] == "queued"
    assert "evaluation_job_id" in response.json()


def test_duplicate_call_is_rejected(client):
    payload = make_payload()

    first_response = client.post("/api/v1/calls", json=payload)
    second_response = client.post("/api/v1/calls", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_invalid_transcript_is_rejected(client):
    payload = make_payload()

    payload["turns"][0]["sequence"] = 2
    payload["turns"][1]["sequence"] = 1

    response = client.post("/api/v1/calls", json=payload)

    assert response.status_code == 422


def test_ingestion_persists_call_and_turns(client):
    payload = make_payload()

    response = client.post("/api/v1/calls", json=payload)

    assert response.status_code == 201

    with next(app.dependency_overrides[get_db]()) as db:
        saved_call = db.get(
            Call,
            UUID(payload["call_id"]),
        )

        assert saved_call is not None
        assert saved_call.agent_id == "support_agent_01"
        assert len(saved_call.transcript_turns) == 2
        assert len(saved_call.evaluation_jobs) == 1

        saved_job = saved_call.evaluation_jobs[0]

        assert saved_job.status == "queued"
        assert saved_job.attempt_count == 0
