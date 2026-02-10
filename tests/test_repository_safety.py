"""Tests for repository trusted-only safety and deterministic loading."""

from pathlib import Path

import pytest

import src.repositories.trusted_content_repository as trusted_content_repository_module
from src.repositories.trusted_content_repository import TrustedContentRepository


def _write_file(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def test_load_documents_is_deterministic_and_complete(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    milestones_dir = tmp_path / "milestones"
    milestones_dir.mkdir()
    _write_file(milestones_dir / "02_early_infancy_2-4_months.txt", "two-to-four")
    _write_file(milestones_dir / "01_newborn_0-2_months.txt", "zero-to-two")
    _write_file(milestones_dir / "03_middle_infancy_4-6_months.txt", "four-to-six")
    monkeypatch.setattr(
        trusted_content_repository_module, "TRUSTED_MILESTONES_DIR", milestones_dir
    )

    repository = TrustedContentRepository()
    documents = repository.load_documents()

    assert [doc.age_range.min_months for doc in documents] == [0, 2, 4]
    assert [doc.age_range.max_months for doc in documents] == [2, 4, 6]
    assert [doc.content for doc in documents] == ["zero-to-two", "two-to-four", "four-to-six"]


def test_repeated_load_documents_calls_return_same_order(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    milestones_dir = tmp_path / "milestones"
    milestones_dir.mkdir()
    _write_file(milestones_dir / "01_newborn_0-2_months.txt", "zero-to-two")
    _write_file(milestones_dir / "02_early_infancy_2-4_months.txt", "two-to-four")
    _write_file(milestones_dir / "03_middle_infancy_4-6_months.txt", "four-to-six")
    monkeypatch.setattr(
        trusted_content_repository_module, "TRUSTED_MILESTONES_DIR", milestones_dir
    )

    repository = TrustedContentRepository()
    documents_first_call = repository.load_documents()
    documents_second_call = repository.load_documents()

    assert documents_first_call == documents_second_call


def test_load_documents_raises_for_missing_milestones_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    missing_dir = tmp_path / "missing-milestones"
    monkeypatch.setattr(
        trusted_content_repository_module, "TRUSTED_MILESTONES_DIR", missing_dir
    )
    repository = TrustedContentRepository()

    with pytest.raises(FileNotFoundError):
        repository.load_documents()


def test_repository_constructor_does_not_allow_directory_override() -> None:
    with pytest.raises(TypeError):
        TrustedContentRepository(milestones_dir="data/noisy")  # type: ignore[call-arg]


def test_noisy_files_on_disk_are_never_loaded_or_returned(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data_dir = tmp_path / "data"
    milestones_dir = data_dir / "milestones"
    noisy_dir = data_dir / "noisy"
    milestones_dir.mkdir(parents=True)
    noisy_dir.mkdir(parents=True)

    _write_file(milestones_dir / "01_newborn_0-2_months.txt", "trusted-newborn-content")
    _write_file(milestones_dir / "02_early_infancy_2-4_months.txt", "trusted-early-content")
    _write_file(noisy_dir / "noisy_generic_advice.txt", "NOISY_SENTINEL_DO_NOT_LEAK")
    _write_file(noisy_dir / "noisy_alt_movements.txt", "NOISY_SENTINEL_DO_NOT_LEAK_2")
    monkeypatch.setattr(
        trusted_content_repository_module, "TRUSTED_MILESTONES_DIR", milestones_dir
    )

    repository = TrustedContentRepository()
    loaded_documents = repository.load_documents()
    resolved_documents = repository.get_documents_for_age(1)

    assert len(loaded_documents) == 2
    assert noisy_dir.exists()
    assert any(noisy_dir.iterdir())
    assert all("noisy" not in doc.title.lower() for doc in loaded_documents)
    assert all("NOISY_SENTINEL" not in doc.content for doc in loaded_documents)
    assert all("NOISY_SENTINEL" not in doc.content for doc in resolved_documents)
