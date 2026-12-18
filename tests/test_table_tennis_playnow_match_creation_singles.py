"""Integration flow for creating a Table Tennis singles match with Play Now."""

import pytest

from pages.table_tennis_playnow_match_creation_singles import TableTennisMatchCreation


@pytest.mark.integration
@pytest.mark.destructive
def test_table_tennis_playnow_match_creation_singles(driver):
    """Create and verify a Table Tennis singles match."""
    match_creation = TableTennisMatchCreation(driver)

    match_creation.complete_match_creation_flow(
        category="Singles",
        opponent=None,
        sets="3",
        ground=None,
        match_type="Male",
    )

    assert match_creation.verify_table_tennis_match_created() is True
