"""Tests for deterministic retriever strategies."""

from pathlib import Path

import pytest

import src.repositories.trusted_content_repository as trusted_content_repository_module
from src.domain.models import UserQuestion
from src.repositories.trusted_content_repository import TrustedContentRepository
from src.retrievers.age_filtered_keyword_retriever import AgeFilteredKeywordRetriever
from src.retrievers.keyword_retriever import KeywordRetriever


def _write_file(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def test_keyword_retriever_ranks_expected_document_highest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    milestones_dir = tmp_path / "milestones"
    milestones_dir.mkdir()
    _write_file(
        milestones_dir / "01_newborn_0-2_months.txt",
        "newborn babies usually begin social smile around two months",
    )
    _write_file(
        milestones_dir / "02_early_infancy_2-4_months.txt",
        "rolling over and tummy time skills emerge",
    )
    monkeypatch.setattr(trusted_content_repository_module, "TRUSTED_MILESTONES_DIR", milestones_dir)

    retriever = KeywordRetriever(TrustedContentRepository())
    evidence = retriever.retrieve(UserQuestion(text="when do babies begin social smile"), top_k=2)

    assert evidence
    assert evidence[0].title == "01_newborn_0-2_months.txt"


def test_age_filtered_retriever_excludes_out_of_age_documents(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    milestones_dir = tmp_path / "milestones"
    milestones_dir.mkdir()
    _write_file(
        milestones_dir / "01_newborn_0-2_months.txt",
        "newborn sleep and soothing tips",
    )
    _write_file(
        milestones_dir / "02_early_infancy_2-4_months.txt",
        "head control and tummy time progression",
    )
    monkeypatch.setattr(trusted_content_repository_module, "TRUSTED_MILESTONES_DIR", milestones_dir)

    retriever = AgeFilteredKeywordRetriever(TrustedContentRepository())
    evidence = retriever.retrieve(UserQuestion(text="tummy time", age_months=1), top_k=3)

    assert evidence
    assert all(item.title == "01_newborn_0-2_months.txt" for item in evidence)


def test_qa_retrieval_never_leaks_noisy_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data_dir = tmp_path / "data"
    milestones_dir = data_dir / "milestones"
    noisy_dir = data_dir / "noisy"
    milestones_dir.mkdir(parents=True)
    noisy_dir.mkdir(parents=True)

    _write_file(milestones_dir / "01_newborn_0-2_months.txt", "trusted milestone sleep content")
    _write_file(noisy_dir / "noisy_generic_advice.txt", "NOISY_SENTINEL_SHOULD_NOT_APPEAR")
    monkeypatch.setattr(trusted_content_repository_module, "TRUSTED_MILESTONES_DIR", milestones_dir)

    retriever = KeywordRetriever(TrustedContentRepository())
    evidence = retriever.retrieve(UserQuestion(text="sleep"), top_k=3)

    assert evidence
    assert all("NOISY_SENTINEL" not in item.content for item in evidence)
    assert all("noisy" not in item.title.lower() for item in evidence)
