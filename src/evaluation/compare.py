"""Comparison utilities for QA strategy outputs."""

from __future__ import annotations

import json
from pathlib import Path

from src.domain.models import AnswerResult


def build_comparison_rows(
    strategy_results: dict[str, list[AnswerResult]],
) -> list[dict[str, object]]:
    """Build deterministic comparison rows from strategy outputs."""
    rows: list[dict[str, object]] = []
    for strategy_name in sorted(strategy_results.keys()):
        for result in strategy_results[strategy_name]:
            rows.append(
                {
                    "strategy": strategy_name,
                    "evidence_ids": list(result.evidence_ids),
                    "confidence": result.confidence,
                    "fallback_used": result.fallback_used,
                    "fallback_reason": result.fallback_reason,
                    "answer_length": len(result.answer_text),
                }
            )
    return rows


def write_comparison_artifact(
    rows: list[dict[str, object]],
    path: Path = Path("artifacts/strategy_comparison.json"),
) -> Path:
    """Write comparison rows to a deterministic local JSON artifact."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows, indent=2, sort_keys=True), encoding="utf-8")
    return path
