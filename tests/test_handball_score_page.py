import pytest

from pages.page_handball_score_page import HandballScorePage


OPPONENT_TEAM_SEARCH = "10"
OPPONENT_TEAM_IDENTIFIER = "10"
MATCH_DURATION_MINUTES = "45"
VENUE_SEARCH = "stbc"
VENUE_EXPECTED_LOCATION = "Kalluru, Kurnool"


@pytest.mark.destructive
def test_handball_match_can_be_created(driver):
    match_page = HandballScorePage(driver)
    match_page.run_full_match_flow(
        OPPONENT_TEAM_SEARCH,
        OPPONENT_TEAM_IDENTIFIER,
        MATCH_DURATION_MINUTES,
        VENUE_SEARCH,
        VENUE_EXPECTED_LOCATION,
    )
