
from collections import Counter

from voxguard.database.models.finding import EvaluationFinding


SEVERITY_WEIGHTS = {
    "critical": 40,
    "high": 25,
    "medium": 15,
    "low": 5,
}


def calculate_risk(findings: list[EvaluationFinding]) -> dict:
    total_score = sum(
        SEVERITY_WEIGHTS.get(finding.severity.lower(), 0)
        for finding in findings
    )

    risk_score = min(total_score, 100)

    if risk_score >= 75:
        risk_level = "critical"
    elif risk_score >= 50:
        risk_level = "high"
    elif risk_score >= 25:
        risk_level = "medium"
    else:
        risk_level = "low"

    severity_counts = Counter(
        finding.severity.lower() for finding in findings
    )

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "total_findings": len(findings),
        "severity_counts": {
            "critical": severity_counts.get("critical", 0),
            "high": severity_counts.get("high", 0),
            "medium": severity_counts.get("medium", 0),
            "low": severity_counts.get("low", 0),
        },
    }
