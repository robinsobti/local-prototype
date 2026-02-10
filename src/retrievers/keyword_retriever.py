"""Deterministic keyword-overlap retriever."""

from __future__ import annotations

import re

from src.domain.models import MilestoneDocument, RetrievedEvidence, UserQuestion
from src.repositories.trusted_content_repository import TrustedContentRepository
from src.retrievers.base import Retriever


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def _score_document(question_tokens: list[str], document: MilestoneDocument) -> float:
    if not question_tokens:
        return 0.0
    document_tokens = set(_tokenize(f"{document.title} {document.content}"))
    overlap = sum(1 for token in question_tokens if token in document_tokens)
    return overlap / len(question_tokens)


class KeywordRetriever(Retriever):
    """Retrieves trusted evidence using deterministic keyword overlap."""

    def __init__(self, repository: TrustedContentRepository) -> None:
        self._repository = repository

    def retrieve(self, question: UserQuestion, top_k: int = 3) -> list[RetrievedEvidence]:
        documents = self._repository.load_documents()
        question_tokens = _tokenize(question.text)
        ranked = sorted(
            documents,
            key=lambda doc: (
                -_score_document(question_tokens, doc),
                doc.age_range.min_months,
                doc.age_range.max_months,
                doc.id,
            ),
        )
        top_documents = ranked[:top_k]
        return [
            RetrievedEvidence(
                doc_id=document.id,
                title=document.title,
                content=document.content,
                score=_score_document(question_tokens, document),
            )
            for document in top_documents
        ]
