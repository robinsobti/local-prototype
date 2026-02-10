"""Runner for executing QA strategies on the same question set."""

from __future__ import annotations

from src.domain.models import AnswerResult, UserQuestion
from src.services.qa_orchestration_service import QAOrchestrationService


class StrategyRunner:
    """Runs multiple QA strategies deterministically."""

    def __init__(self, services: list[QAOrchestrationService]) -> None:
        self._services = services

    def run(self, questions: list[UserQuestion], top_k: int = 3) -> dict[str, list[AnswerResult]]:
        results: dict[str, list[AnswerResult]] = {}
        for service in self._services:
            service_results = [service.answer_question(question, top_k=top_k) for question in questions]
            if service_results:
                results[service_results[0].strategy] = service_results
        return results
