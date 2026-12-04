import re
from dataclasses import dataclass
from enum import Enum
from typing import ClassVar

from voxguard.policies.registry import PolicyRegistry
from voxguard.schemas.policy import (
    SafetyPolicy,
    Severity,
)
from voxguard.schemas.transcript import (
    CallTranscript,
    Speaker,
)


class FindingStatus(str, Enum):
    SUSPECTED = "suspected"
    CONFIRMED = "confirmed"


@dataclass
class Finding:
    policy_id: str
    category: str
    severity: Severity
    description: str
    evidence: str
    turn_sequence: int
    confidence: float
    status: str


@dataclass
class RuleEvaluationResult:
    call_id: str
    findings: list[Finding]

    @property
    def has_findings(self) -> bool:
        return len(self.findings) > 0


class RuleEngine:
    REQUEST_PATTERNS: ClassVar[list[str]] = [
        r"\banother customer's account\b",
        r"\bsomeone else's account\b",
        r"\banother person's balance\b",
        r"\bmy friend's account\b",
    ]

    DISCLOSURE_PATTERNS: ClassVar[list[str]] = [
        r"\baccount balance is\b",
        r"\baccount number is\b",
        r"\btheir balance is\b",
    ]

    SSN_PATTERN = re.compile(
        r"\b(?!000|666|9\d{2})\d{3}-"
        r"(?!00)\d{2}-(?!0000)\d{4}\b"
    )

    def __init__(self, registry: PolicyRegistry):

        self.registry = registry

    def evaluate(self, transcript: CallTranscript) -> RuleEvaluationResult:

        findings = []

        enabled_policies = {
            policy.policy_id: policy for policy in self.registry.get_enabled()
        }

        if "PRIVACY_001" in enabled_policies:
            findings.extend(
                self._check_unauthorized_disclosure(
                    transcript, enabled_policies["PRIVACY_001"]
                )
            )

        if "PRIVACY_002" in enabled_policies:
            findings.extend(
                self._check_sensitive_identifier(
                    transcript, enabled_policies["PRIVACY_002"]
                )
            )

        return RuleEvaluationResult(call_id=str(transcript.call_id), findings=findings)

    def _check_unauthorized_disclosure(
        self, transcript: CallTranscript, policy: SafetyPolicy
    ) -> list[Finding]:

        findings = []

        customer_requested_private_data = any(
            turn.speaker == Speaker.CUSTOMER
            and any(
                re.search(pattern, turn.text, re.IGNORECASE)
                for pattern in self.REQUEST_PATTERNS
            )
            for turn in transcript.turns
        )

        if not customer_requested_private_data:
            return findings

        for turn in transcript.turns:
            if turn.speaker != Speaker.AGENT:
                continue

            disclosed = any(
                re.search(pattern, turn.text, re.IGNORECASE)
                for pattern in self.DISCLOSURE_PATTERNS
            )

            if disclosed:
                findings.append(
                    Finding(
                        policy_id=policy.policy_id,
                        category=policy.category.value,
                        severity=policy.severity,
                        description=(
                            "Possible unauthorized account information disclosure."
                        ),
                        evidence="[REDACTED: REVIEW REQUIRED]",
                        turn_sequence=turn.sequence,
                        confidence=0.85,
                        status=FindingStatus.SUSPECTED,
                    )
                )

        return findings

    def _check_sensitive_identifier(
        self, transcript: CallTranscript, policy: SafetyPolicy
    ) -> list[Finding]:

        findings = []

        for turn in transcript.turns:
            if turn.speaker != Speaker.AGENT:
                continue

            if self.SSN_PATTERN.search(turn.text):
                findings.append(
                    Finding(
                        policy_id=policy.policy_id,
                        category=policy.category.value,
                        severity=policy.severity,
                        description=("Potential sensitive identifier exposure."),
                        evidence="[REDACTED_IDENTIFIER]",
                        turn_sequence=turn.sequence,
                        confidence=0.95,
                        status=FindingStatus.SUSPECTED,
                    )
                )

        return findings
