"""Tests for QA formatter outputs."""

import json

from src.domain.models import AnswerResult
from src.formatters.qa_formatter import QAFormatter


def test_qa_formatter_text_includes_required_fields() -> None:
    formatter = QAFormatter(output_format="text")
    result = AnswerResult(
        answer_text="answer",
        strategy="keyword",
        evidence_ids=("01", "02"),
        confidence=0.8,
        fallback_used=False,
        fallback_reason=None,
    )

    output = formatter.format_result(result)

    assert "Strategy: keyword" in output
    assert "Confidence: 0.8" in output
    assert "Evidence IDs: 01, 02" in output


def test_qa_formatter_json_returns_structured_payload() -> None:
    formatter = QAFormatter(output_format="json")
    result = AnswerResult(
        answer_text="answer",
        strategy="keyword",
        evidence_ids=("01",),
        confidence=0.8,
        fallback_used=True,
        fallback_reason="low_similarity_score",
    )

    output = formatter.format_result(result)
    payload = json.loads(output)

    assert payload["strategy"] == "keyword"
    assert payload["fallback_used"] is True
    assert payload["evidence_ids"] == ["01"]
