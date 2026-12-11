"""Integration flow for creating a badminton singles match with Play Now."""

import pytest

from pages.badminton_playnow_match_creation_singles import SetMatchCreation


@pytest.mark.integration
@pytest.mark.destructive
def test_badminton_playnow_match_creation_singles(driver):
    """Create and verify a badminton singles match."""
    match_creation = SetMatchCreation(driver)

    match_creation.complete_match_creation_flow(
        category="Singles",
        opponent=None,
        sets="3",
        ground=None,
        match_type="Male",
    )

    assert match_creation.verify_match_created() is True
