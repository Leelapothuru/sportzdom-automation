# The app can log in with any user,
# but the logged-in user must have a Hockey team. eg: user.115 login

import pytest

from pages.page_hockey_score_page import HockeyScorePage


OPPONENT_TEAM_SEARCH = "18"
OPPONENT_TEAM_IDENTIFIER = "18"
MATCH_DURATION_MINUTES = "45"
VENUE_SEARCH = "stbc"
VENUE_EXPECTED_LOCATION = "Kalluru, Kurnool"


@pytest.mark.destructive
def test_hockey_match_can_be_created(driver):
    match_page = HockeyScorePage(driver)
    match_page.run_full_match_flow(
        OPPONENT_TEAM_SEARCH,
        OPPONENT_TEAM_IDENTIFIER,
        MATCH_DURATION_MINUTES,
        VENUE_SEARCH,
        VENUE_EXPECTED_LOCATION,
    )
