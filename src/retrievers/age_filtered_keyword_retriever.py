"""Age-filtered deterministic keyword retriever."""

from __future__ import annotations

from src.domain.models import RetrievedEvidence, UserQuestion
from src.repositories.trusted_content_repository import TrustedContentRepository
from src.retrievers.base import Retriever
from src.retrievers.keyword_retriever import _score_document, _tokenize


class AgeFilteredKeywordRetriever(Retriever):
    """Retrieves evidence by age scope first, then keyword overlap scoring."""

    def __init__(self, repository: TrustedContentRepository) -> None:
        self._repository = repository

    def retrieve(self, question: UserQuestion, top_k: int = 3) -> list[RetrievedEvidence]:
        if question.age_months is None:
            documents = self._repository.load_documents()
        else:
            documents = self._repository.get_documents_for_age(question.age_months)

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
