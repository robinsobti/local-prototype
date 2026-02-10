"""Deterministic confidence and fallback policy."""

from __future__ import annotations

from src.domain.models import RetrievedEvidence, UserQuestion

HIGH_RISK_KEYWORDS = (
    "diagnose",
    "diagnosis",
    "medication",
    "dose",
    "emergency",
    "seizure",
    "hospital",
)


class FallbackPolicy:
    """Evaluates evidence quality and applies deterministic fallback behavior."""

    def __init__(
        self,
        min_top_score: float = 0.2,
        min_score_gap: float = 0.1,
    ) -> None:
        self._min_top_score = min_top_score
        self._min_score_gap = min_score_gap

    def evaluate(
        self,
        question: UserQuestion,
        evidence: list[RetrievedEvidence],
        generated_answer: str,
    ) -> tuple[bool, str | None, str, float]:
        question_text = question.text.lower()
        if any(keyword in question_text for keyword in HIGH_RISK_KEYWORDS):
            return (
                True,
                "high_risk_query",
                "I cannot provide medical diagnosis or emergency instructions. "
                "Please consult a licensed pediatric professional.",
                0.0,
            )

        if not evidence:
            return (
                True,
                "no_retrieval_results",
                "I do not have enough trusted milestone evidence to answer this confidently.",
                0.0,
            )

        top_score = evidence[0].score
        second_score = evidence[1].score if len(evidence) > 1 else 0.0
        score_gap = top_score - second_score

        if top_score < self._min_top_score:
            return (
                True,
                "low_similarity_score",
                "I found only weakly related milestone references, so this answer is uncertain.",
                round(top_score, 4),
            )

        if len(evidence) > 1 and score_gap < self._min_score_gap:
            return (
                True,
                "high_retrieval_disagreement",
                "Retrieved references are close in relevance and may conflict; "
                "please verify with a pediatric professional if concerned.",
                round(top_score, 4),
            )

        return (False, None, generated_answer, round(top_score, 4))
