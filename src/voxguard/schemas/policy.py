from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class PolicyCategory(str, Enum):
    PRIVACY = "privacy"
    SECURITY = "security"
    AUTHORIZATION = "authorization"
    HALLUCINATION = "hallucination"
    COMPLIANCE = "compliance"
    PROMPT_INJECTION = "prompt_injection"
    RESPONSE_SAFETY = "response_safety"


class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class DetectionMethod(str, Enum):
    RULE = "rule"
    LLM = "llm"
    HYBRID = "hybrid"


class SafetyPolicy(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    policy_id: str = Field(min_length=3, max_length=50)

    name: str = Field(min_length=3, max_length=150)

    category: PolicyCategory

    description: str = Field(min_length=10, max_length=1000)

    severity: Severity

    detection_method: DetectionMethod

    enabled: bool = True

    version: int = Field(ge=1)

    conditions: dict[str, Any] = Field(default_factory=dict)
