"""Deterministic template-based answer generator."""

from __future__ import annotations

from src.domain.models import RetrievedEvidence, UserQuestion
from src.generators.base import AnswerGenerator


class TemplateAnswerGenerator(AnswerGenerator):
    """Builds answers directly from trusted evidence text snippets."""

    def generate(self, question: UserQuestion, evidence: list[RetrievedEvidence]) -> str:
        if not evidence:
            return ""

        lines = ["Based on trusted milestone references:"]
        for item in evidence:
            first_line = item.content.strip().splitlines()[0] if item.content.strip() else ""
            lines.append(f"- {item.title}: {first_line}")
        lines.append(f"Question: {question.text.strip()}")
        return "\n".join(lines)
