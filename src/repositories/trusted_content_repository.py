"""Repository layer for trusted content access."""

from __future__ import annotations

from pathlib import Path
from typing import List

from src.domain.models import AgeRange, MilestoneDocument
from src.repositories.age_filename_parser import parse_milestone_filename

TRUSTED_MILESTONES_DIR = Path("data/milestones")


class TrustedContentRepository:
    """Provides access to trusted milestone documents.

    Age semantics and filename rules are defined in ``docs/age-resolution.md``.
    """

    def __init__(self) -> None:
        self._milestones_dir = TRUSTED_MILESTONES_DIR
        self._milestone_documents: List[MilestoneDocument] = []
        self._is_loaded = False

    def load_documents(self) -> List[MilestoneDocument]:
        """Load and cache all milestone documents in deterministic order."""
        documents: List[MilestoneDocument] = []

        for path in sorted(self._milestones_dir.iterdir(), key=lambda item: item.name):
            if not path.is_file():
                continue

            parsed = parse_milestone_filename(path.name)
            age_range = AgeRange(
                min_months=parsed.min_age_months,
                max_months=parsed.max_age_months,
            )
            documents.append(
                MilestoneDocument(
                    id=path.stem,
                    age_months=age_range.min_months,
                    title=path.name,
                    content=path.read_text(encoding="utf-8"),
                    tags=[],
                    age_range=age_range,
                )
            )

        documents.sort(
            key=lambda doc: (
                doc.age_range.min_months,
                doc.age_range.max_months,
                doc.id,
            )
        )
        self._milestone_documents = documents
        self._is_loaded = True
        return list(self._milestone_documents)

    def get_documents_for_age(self, age_months: int) -> List[MilestoneDocument]:
        """Return documents whose ranges contain ``age_months`` using [min, max)."""
        if age_months < 0:
            raise ValueError("age_months must be non-negative")

        if not self._is_loaded:
            self.load_documents()

        return [
            document
            for document in self._milestone_documents
            if document.age_range.contains(age_months)
        ]
