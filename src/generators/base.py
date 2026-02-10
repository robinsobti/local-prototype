"""Generator interface for QA answer construction."""

from __future__ import annotations

from abc import ABC, abstractmethod

from src.domain.models import RetrievedEvidence, UserQuestion


class AnswerGenerator(ABC):
    """Interface for generating answers from trusted evidence."""

    @abstractmethod
    def generate(self, question: UserQuestion, evidence: list[RetrievedEvidence]) -> str:
        """Generate an answer string using only provided evidence."""
        raise NotImplementedError
