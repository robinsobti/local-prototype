"""Tests for milestone filename parser success and fail-fast behavior."""

import pytest

from src.repositories.age_filename_parser import parse_milestone_filename


def test_parse_milestone_filename_valid_basename() -> None:
    parsed = parse_milestone_filename("02_early_infancy_2-4_months.txt")

    assert parsed.sequence == 2
    assert parsed.slug == "early_infancy"
    assert parsed.min_age_months == 2
    assert parsed.max_age_months == 4


def test_parse_milestone_filename_valid_full_path() -> None:
    parsed = parse_milestone_filename(
        "data/milestones/10_pre_preschool_32-36_months.txt"
    )

    assert parsed.sequence == 10
    assert parsed.slug == "pre_preschool"
    assert parsed.min_age_months == 32
    assert parsed.max_age_months == 36


@pytest.mark.parametrize(
    "filename, message_fragment",
    [
        ("invalid.txt", "Invalid milestone filename format"),
        ("02_EarlyInfancy_2-4_months.txt", "Invalid milestone filename format"),
        ("02_early_infancy_4-2_months.txt", "Expected max > min"),
        ("02_early_infancy_2-2_months.txt", "Expected max > min"),
    ],
)
def test_parse_milestone_filename_invalid_fail_fast(
    filename: str, message_fragment: str
) -> None:
    with pytest.raises(ValueError, match=message_fragment):
        parse_milestone_filename(filename)
