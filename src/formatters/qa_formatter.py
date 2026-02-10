"""Formatting helpers for QA outputs and strategy comparisons."""

from __future__ import annotations

import json

from src.domain.models import AnswerResult


class QAFormatter:
    """Formats QA outputs for text or JSON responses."""

    def __init__(self, output_format: str = "text") -> None:
        self._output_format = output_format

    def format_result(self, result: AnswerResult) -> str:
        if self._output_format == "json":
            return json.dumps(
                {
                    "answer_text": result.answer_text,
                    "strategy": result.strategy,
                    "evidence_ids": list(result.evidence_ids),
                    "confidence": result.confidence,
                    "fallback_used": result.fallback_used,
                    "fallback_reason": result.fallback_reason,
                },
                sort_keys=True,
            )
        return (
            f"Strategy: {result.strategy}\n"
            f"Confidence: {result.confidence}\n"
            f"Fallback Used: {result.fallback_used}\n"
            f"Fallback Reason: {result.fallback_reason}\n"
            f"Evidence IDs: {', '.join(result.evidence_ids) if result.evidence_ids else '(none)'}\n\n"
            f"{result.answer_text}"
        )

    def format_comparison(self, rows: list[dict[str, object]]) -> str:
        if self._output_format == "json":
            return json.dumps(rows, sort_keys=True)

        lines = ["Strategy Comparison:"]
        for row in rows:
            lines.append(
                f"- strategy={row['strategy']}, confidence={row['confidence']}, "
                f"fallback_used={row['fallback_used']}, answer_length={row['answer_length']}"
            )
        return "\n".join(lines)
