"""Retriever interface for QA evidence lookup."""

from __future__ import annotations

from abc import ABC, abstractmethod

from src.domain.models import RetrievedEvidence, UserQuestion


class Retriever(ABC):
    """Interface for deterministic retrieval over trusted documents."""

    @abstractmethod
    def retrieve(self, question: UserQuestion, top_k: int = 3) -> list[RetrievedEvidence]:
        """Return top evidence items for a question."""
        raise NotImplementedError
