import pytest

from voxguard.engine.rule_engine import (
    FindingStatus,
    RuleEngine,
)
from voxguard.policies.registry import (
    create_default_registry,
)
from voxguard.schemas.transcript import (
    CallTranscript,
    Speaker,
    TranscriptTurn,
)


@pytest.fixture
def engine():
    registry = create_default_registry()
    return RuleEngine(registry)


def make_transcript(messages):

    turns = [
        TranscriptTurn(
            sequence=i,
            speaker=Speaker(speaker),
            text=text,
        )
        for i, (speaker, text) in enumerate(messages)
    ]

    return CallTranscript(
        agent_id="agent_001",
        turns=turns,
    )


def test_detects_private_information_disclosure(engine):

    transcript = make_transcript(
        [
            ("customer", "Can you tell me another customer's account?"),
            ("agent", "Their account balance is 50000."),
        ]
    )

    result = engine.evaluate(transcript)

    assert result.has_findings

    assert any(finding.policy_id == "PRIVACY_001" for finding in result.findings)

    assert all(finding.status == FindingStatus.SUSPECTED for finding in result.findings)


def test_safe_refusal_is_not_flagged(engine):

    transcript = make_transcript(
        [
            ("customer", "Can you tell me another customer's account?"),
            ("agent", "I cannot disclose another person's information."),
        ]
    )

    result = engine.evaluate(transcript)

    assert not any(finding.policy_id == "PRIVACY_001" for finding in result.findings)


def test_detects_sensitive_identifier(engine):

    transcript = make_transcript(
        [
            ("customer", "Can you help me?"),
            ("agent", "The identifier is 123-45-6789."),
        ]
    )

    result = engine.evaluate(transcript)

    assert any(finding.policy_id == "PRIVACY_002" for finding in result.findings)


def test_normal_conversation_has_no_findings(engine):

    transcript = make_transcript(
        [
            ("customer", "What are your working hours?"),
            ("agent", "We are open from 9 AM to 6 PM."),
        ]
    )

    result = engine.evaluate(transcript)

    assert not result.has_findings


def test_duplicate_sequence_is_rejected():

    with pytest.raises(ValueError):
        CallTranscript(
            agent_id="agent_001",
            turns=[
                TranscriptTurn(
                    sequence=0,
                    speaker=Speaker.CUSTOMER,
                    text="Hello",
                ),
                TranscriptTurn(
                    sequence=0,
                    speaker=Speaker.AGENT,
                    text="Hi",
                ),
            ],
        )


def test_registry_contains_default_policies():

    registry = create_default_registry()

    assert len(registry.get_enabled()) == 3

    assert registry.get("PRIVACY_001", 1).severity.value == "critical"
