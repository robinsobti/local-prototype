"""QA orchestration flow for retrieval, generation, and fallback."""

from __future__ import annotations

from src.domain.models import AnswerResult, UserQuestion
from src.generators.base import AnswerGenerator
from src.safety.fallback import FallbackPolicy
from src.retrievers.base import Retriever


class QAOrchestrationService:
    """Coordinates retriever, generator, and fallback policy for QA."""

    def __init__(
        self,
        retriever: Retriever,
        generator: AnswerGenerator,
        fallback_policy: FallbackPolicy,
        strategy_name: str,
    ) -> None:
        self._retriever = retriever
        self._generator = generator
        self._fallback_policy = fallback_policy
        self._strategy_name = strategy_name

    def answer_question(self, question: UserQuestion, top_k: int = 3) -> AnswerResult:
        evidence = self._retriever.retrieve(question, top_k=top_k)
        generated_answer = self._generator.generate(question, evidence)
        fallback_used, fallback_reason, answer_text, confidence = self._fallback_policy.evaluate(
            question=question,
            evidence=evidence,
            generated_answer=generated_answer,
        )
        return AnswerResult(
            answer_text=answer_text,
            strategy=self._strategy_name,
            evidence_ids=tuple(item.doc_id for item in evidence),
            confidence=confidence,
            fallback_used=fallback_used,
            fallback_reason=fallback_reason,
        )
