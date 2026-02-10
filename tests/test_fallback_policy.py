"""Tests for deterministic fallback behavior."""

from src.domain.models import RetrievedEvidence, UserQuestion
from src.safety.fallback import FallbackPolicy


def test_fallback_policy_returns_uncertainty_when_no_evidence() -> None:
    policy = FallbackPolicy()
    fallback_used, reason, text, confidence = policy.evaluate(
        question=UserQuestion(text="when should baby clap"),
        evidence=[],
        generated_answer="",
    )

    assert fallback_used is True
    assert reason == "no_retrieval_results"
    assert "enough trusted milestone evidence" in text
    assert confidence == 0.0


def test_fallback_policy_refuses_high_risk_questions() -> None:
    policy = FallbackPolicy()
    evidence = [
        RetrievedEvidence(doc_id="01", title="01.txt", content="trusted text", score=0.9),
    ]
    fallback_used, reason, text, confidence = policy.evaluate(
        question=UserQuestion(text="what medication dose should I give"),
        evidence=evidence,
        generated_answer="some generated answer",
    )

    assert fallback_used is True
    assert reason == "high_risk_query"
    assert "cannot provide medical diagnosis" in text
    assert confidence == 0.0


def test_fallback_policy_keeps_generated_answer_when_confident() -> None:
    policy = FallbackPolicy(min_top_score=0.2, min_score_gap=0.1)
    evidence = [
        RetrievedEvidence(doc_id="01", title="01.txt", content="trusted text", score=0.9),
        RetrievedEvidence(doc_id="02", title="02.txt", content="trusted text", score=0.6),
    ]
    fallback_used, reason, text, confidence = policy.evaluate(
        question=UserQuestion(text="how to support tummy time"),
        evidence=evidence,
        generated_answer="trusted generated answer",
    )

    assert fallback_used is False
    assert reason is None
    assert text == "trusted generated answer"
    assert confidence == 0.9
