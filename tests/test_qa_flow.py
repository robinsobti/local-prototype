"""Tests for QA orchestration and CLI-facing helpers."""

from pathlib import Path

import pytest

import src.repositories.trusted_content_repository as trusted_content_repository_module
from src.main import run_qa_orchestration
from src.domain.models import UserQuestion
from src.generators.template_generator import TemplateAnswerGenerator
from src.repositories.trusted_content_repository import TrustedContentRepository
from src.retrievers.keyword_retriever import KeywordRetriever
from src.safety.fallback import FallbackPolicy
from src.services.qa_orchestration_service import QAOrchestrationService


def _write_file(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def test_qa_orchestration_is_deterministic_for_same_question(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    milestones_dir = tmp_path / "milestones"
    milestones_dir.mkdir()
    _write_file(milestones_dir / "01_newborn_0-2_months.txt", "social smile appears around two months")
    monkeypatch.setattr(trusted_content_repository_module, "TRUSTED_MILESTONES_DIR", milestones_dir)

    service = QAOrchestrationService(
        retriever=KeywordRetriever(TrustedContentRepository()),
        generator=TemplateAnswerGenerator(),
        fallback_policy=FallbackPolicy(),
        strategy_name="keyword",
    )
    question = UserQuestion(text="when does social smile appear")

    first = service.answer_question(question)
    second = service.answer_question(question)

    assert first == second


def test_cli_compare_strategy_returns_both_strategies(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    milestones_dir = tmp_path / "milestones"
    milestones_dir.mkdir()
    _write_file(milestones_dir / "01_newborn_0-2_months.txt", "sleep and soothing")
    _write_file(milestones_dir / "02_early_infancy_2-4_months.txt", "rolling and tummy time")
    monkeypatch.setattr(trusted_content_repository_module, "TRUSTED_MILESTONES_DIR", milestones_dir)

    output = run_qa_orchestration(
        question_text="tummy time",
        strategy="compare",
        output_format="text",
        age_months=3,
    )

    assert "strategy=keyword" in output
    assert "strategy=age-filtered-keyword" in output


def test_cli_keyword_strategy_is_repeatable_for_same_input(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    milestones_dir = tmp_path / "milestones"
    milestones_dir.mkdir()
    _write_file(milestones_dir / "01_newborn_0-2_months.txt", "social smile appears around two months")
    monkeypatch.setattr(trusted_content_repository_module, "TRUSTED_MILESTONES_DIR", milestones_dir)

    first = run_qa_orchestration(
        question_text="when does social smile appear",
        strategy="keyword",
        output_format="json",
        age_months=2,
    )
    second = run_qa_orchestration(
        question_text="when does social smile appear",
        strategy="keyword",
        output_format="json",
        age_months=2,
    )

    assert first == second
