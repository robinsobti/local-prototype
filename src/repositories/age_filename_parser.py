"""Filename parsing helpers for milestone age ranges."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

MILESTONE_FILENAME_PATTERN = re.compile(
    r"^(?P<sequence>\d+)_(?P<slug>[a-z0-9_]+)_(?P<min>\d+)-(?P<max>\d+)_months\.txt$"
)


@dataclass(frozen=True)
class ParsedMilestoneFilename:
    """Structured metadata parsed from a milestone filename."""

    sequence: int
    slug: str
    min_age_months: int
    max_age_months: int


def parse_milestone_filename(filename: str) -> ParsedMilestoneFilename:
    """Parse and validate milestone filename metadata.

    Canonical rules are defined in ``docs/age-resolution.md``.
    Expected filename format:
    ``<sequence>_<slug>_<min>-<max>_months.txt``.

    Raises:
        ValueError: If filename format is invalid or age bounds are non-increasing.
    """

    basename = Path(filename).name
    match = MILESTONE_FILENAME_PATTERN.match(basename)
    if not match:
        raise ValueError(
            "Invalid milestone filename format: "
            f"{basename!r}. Expected '<sequence>_<slug>_<min>-<max>_months.txt'."
        )

    sequence = int(match.group("sequence"))
    slug = match.group("slug")
    min_age_months = int(match.group("min"))
    max_age_months = int(match.group("max"))

    if max_age_months <= min_age_months:
        raise ValueError(
            "Invalid milestone age range in filename: "
            f"{basename!r}. Expected max > min."
        )

    return ParsedMilestoneFilename(
        sequence=sequence,
        slug=slug,
        min_age_months=min_age_months,
        max_age_months=max_age_months,
    )
