"""Tests for strategy runner and comparison utilities."""

from pathlib import Path

import pytest

import src.repositories.trusted_content_repository as trusted_content_repository_module
from src.domain.models import UserQuestion
from src.evaluation.compare import build_comparison_rows
from src.evaluation.strategy_runner import StrategyRunner
from src.generators.template_generator import TemplateAnswerGenerator
from src.repositories.trusted_content_repository import TrustedContentRepository
from src.retrievers.age_filtered_keyword_retriever import AgeFilteredKeywordRetriever
from src.retrievers.keyword_retriever import KeywordRetriever
from src.safety.fallback import FallbackPolicy
from src.services.qa_orchestration_service import QAOrchestrationService


def _write_file(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def _build_services(repository: TrustedContentRepository) -> list[QAOrchestrationService]:
    return [
        QAOrchestrationService(
            retriever=KeywordRetriever(repository),
            generator=TemplateAnswerGenerator(),
            fallback_policy=FallbackPolicy(),
            strategy_name="keyword",
        ),
        QAOrchestrationService(
            retriever=AgeFilteredKeywordRetriever(repository),
            generator=TemplateAnswerGenerator(),
            fallback_policy=FallbackPolicy(),
            strategy_name="age-filtered-keyword",
        ),
    ]


def test_strategy_runner_returns_non_empty_results_for_both_strategies(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    milestones_dir = tmp_path / "milestones"
    milestones_dir.mkdir()
    _write_file(milestones_dir / "01_newborn_0-2_months.txt", "social smile at around two months")
    _write_file(milestones_dir / "02_early_infancy_2-4_months.txt", "head control and rolling progression")
    monkeypatch.setattr(trusted_content_repository_module, "TRUSTED_MILESTONES_DIR", milestones_dir)

    repository = TrustedContentRepository()
    runner = StrategyRunner(_build_services(repository))
    results = runner.run([UserQuestion(text="when do babies social smile", age_months=2)])

    assert sorted(results.keys()) == ["age-filtered-keyword", "keyword"]
    assert all(results[name] for name in results)


def test_strategy_comparison_rows_are_deterministic(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    milestones_dir = tmp_path / "milestones"
    milestones_dir.mkdir()
    _write_file(milestones_dir / "01_newborn_0-2_months.txt", "sleep patterns in early months")
    _write_file(milestones_dir / "02_early_infancy_2-4_months.txt", "rolling over signs")
    monkeypatch.setattr(trusted_content_repository_module, "TRUSTED_MILESTONES_DIR", milestones_dir)

    repository = TrustedContentRepository()
    runner = StrategyRunner(_build_services(repository))
    question = UserQuestion(text="rolling signs", age_months=3)

    first = build_comparison_rows(runner.run([question]))
    second = build_comparison_rows(runner.run([question]))

    assert first == second
    assert first
