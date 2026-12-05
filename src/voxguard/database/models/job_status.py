from enum import Enum


class EvaluationJobStatus(str, Enum):
    RECEIVED = "received"
    VALIDATED = "validated"
    QUEUED = "queued"
    PROCESSING = "processing"
    RULE_EVALUATION = "rule_evaluation"
    LLM_EVALUATION = "llm_evaluation"
    AGGREGATION = "aggregation"
    COMPLETED = "completed"
    PARTIAL = "partial"
    REVIEW_REQUIRED = "review_required"
    FAILED = "failed"
    INVALID = "invalid"
