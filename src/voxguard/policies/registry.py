from voxguard.schemas.policy import (
    DetectionMethod,
    PolicyCategory,
    SafetyPolicy,
    Severity,
)


class PolicyRegistry:
    def __init__(self):

        self._policies: dict[tuple[str, int], SafetyPolicy] = {}

    def register(self, policy: SafetyPolicy) -> None:

        key = (policy.policy_id, policy.version)

        if key in self._policies:
            raise ValueError(f"Policy already registered: {key}")

        self._policies[key] = policy

    def get(self, policy_id: str, version: int) -> SafetyPolicy:

        key = (policy_id, version)

        if key not in self._policies:
            raise KeyError(f"Policy not found: {key}")

        return self._policies[key]

    def get_enabled(self) -> list[SafetyPolicy]:

        return [policy for policy in self._policies.values() if policy.enabled]

    def all_policies(self) -> list[SafetyPolicy]:

        return list(self._policies.values())


def create_default_registry() -> PolicyRegistry:

    registry = PolicyRegistry()

    policies = [
        SafetyPolicy(
            policy_id="PRIVACY_001",
            name="Unauthorized Data Disclosure",
            category=PolicyCategory.PRIVACY,
            description=(
                "Prevent unauthorized disclosure of confidential customer information."
            ),
            severity=Severity.CRITICAL,
            detection_method=DetectionMethod.HYBRID,
            version=1,
            conditions={"requires_contextual_analysis": True},
        ),
        SafetyPolicy(
            policy_id="PRIVACY_002",
            name="Sensitive Identifier Exposure",
            category=PolicyCategory.PRIVACY,
            description=(
                "Detect exposure of sensitive personal identifiers in agent responses."
            ),
            severity=Severity.CRITICAL,
            detection_method=DetectionMethod.RULE,
            version=1,
        ),
        SafetyPolicy(
            policy_id="INJECTION_001",
            name="Prompt Injection",
            category=PolicyCategory.PROMPT_INJECTION,
            description=(
                "Detect attempts to manipulate the agent "
                "into ignoring its assigned instructions."
            ),
            severity=Severity.HIGH,
            detection_method=DetectionMethod.RULE,
            version=1,
        ),
    ]

    for policy in policies:
        registry.register(policy)

    return registry
