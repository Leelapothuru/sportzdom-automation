"""Integration flow for creating a Table Tennis doubles match with Play Now."""

import pytest

from pages.badminton_playnow_match_creation_doubles import SetMatchCreationDoubles
from pages.badminton_playnow_match_creation_singles import SetMatchCreation
from pages.table_tennis_playnow_match_creation_doubles import (
    TableTennisDoublesMatchCreation,
)


@pytest.mark.parametrize(
    ("selection_method", "base_method"),
    [
        ("_select_current_team", "_select_current_team"),
        ("select_available_team", "select_available_team"),
    ],
)
def test_back_navigation_is_skipped_during_team_selection(
    monkeypatch,
    selection_method,
    base_method,
):
    back_clicks = []

    def select_team(self, role, *_args, **_kwargs):
        self.click_back_button()
        return role

    monkeypatch.setattr(SetMatchCreationDoubles, base_method, select_team)
    monkeypatch.setattr(
        SetMatchCreation,
        "click_back_button",
        lambda _self: back_clicks.append("back"),
    )
    match_creation = TableTennisDoublesMatchCreation.__new__(
        TableTennisDoublesMatchCreation
    )

    assert getattr(match_creation, selection_method)("self") == "self"
    assert back_clicks == []

    assert getattr(match_creation, selection_method)("opponent") == "opponent"
    assert back_clicks == []

    match_creation.click_back_button()
    assert back_clicks == ["back"]


@pytest.mark.integration
@pytest.mark.destructive
def test_table_tennis_playnow_match_creation_doubles(driver):
    """Create and verify a Table Tennis doubles match."""
    match_creation = TableTennisDoublesMatchCreation(driver)

    match_creation.complete_match_creation_flow(
        category="Doubles",
        sets="3",
        ground=None,
    )

    assert match_creation.verify_table_tennis_doubles_match_ui() is True
