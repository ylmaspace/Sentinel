"""Transparent analysis metrics; these are coverage/confidence indicators, not safety probabilities."""
from dataclasses import dataclass

@dataclass(frozen=True)
class AnalysisMetrics:
    applicable_checks: int
    completed_checks: int
    coverage_percent: float
    confidence: str
    risk_index: int | None
    recommendation: str

def build_metrics(applicable: int, completed: int, risk_index: int | None = None) -> AnalysisMetrics:
    applicable = max(0, int(applicable))
    completed = min(applicable, max(0, int(completed)))
    coverage = round(completed / applicable * 100, 1) if applicable else 0.0
    confidence = "LOW" if coverage < 40 else "MODERATE" if coverage < 80 else "HIGH"
    if risk_index is None:
        recommendation = "Review: insufficient evidence to make a safety recommendation."
    elif risk_index >= 70:
        recommendation = "Avoid using this file; consider removal using trusted system tools."
    elif risk_index >= 35:
        recommendation = "Review further; do not rely on the file yet."
    else:
        recommendation = "No significant indicators observed in completed checks; this is not a guarantee."
    return AnalysisMetrics(applicable, completed, coverage, confidence, risk_index, recommendation)
