import pytest

from pages.page_football_score_page import FootballScorePage
from utils.football_score_texts import FootballScoreTexts as Texts


OPPONENT_TEAM_SEARCH = "367"
OPPONENT_TEAM_IDENTIFIER = "367"
MATCH_DURATION_MINUTES = "45"
VENUE_SEARCH = "stbc"
VENUE_EXPECTED_LOCATION = "Kalluru, Kurnool"


@pytest.mark.destructive
def test_football_match_can_be_created(driver):
    match_page = FootballScorePage(driver)
    match_page.activate_app()
    match_page.open_play_now_flow()
    match_page.select_gender()

    own_team = match_page.select_team(Texts.YOUR_SIDE)
    assert own_team, Texts.TEAM_SELECTION_FAILED

    opponent_team = match_page.select_team(
        Texts.OPPONENT,
        search_term=OPPONENT_TEAM_SEARCH,
        team_identifier=OPPONENT_TEAM_IDENTIFIER,
    )
    assert OPPONENT_TEAM_IDENTIFIER in opponent_team.casefold(), (
        Texts.TEAM_SELECTION_FAILED
    )

    match_page.select_player_format()
    duration = match_page.set_duration(MATCH_DURATION_MINUTES)
    assert duration == MATCH_DURATION_MINUTES, Texts.DURATION_NOT_ACCEPTED

    venue = match_page.select_venue(
        VENUE_SEARCH,
        VENUE_EXPECTED_LOCATION,
    )
    assert VENUE_EXPECTED_LOCATION.casefold() in venue.casefold(), (
        Texts.VENUE_NOT_SELECTED
    )

    assert match_page.submit_match(), Texts.MATCH_CONFIRMATION_NOT_DISMISSED
    match_page.open_self_team_player_picker()
    match_page.select_self_team_players()
    match_page.confirm_self_lineup_and_open_opponent_player_picker(
        OPPONENT_TEAM_IDENTIFIER
    )
    match_page.select_opponent_team_players_and_set_scorer()
    match_page.complete_toss_setup(OPPONENT_TEAM_IDENTIFIER)
    match_page.start_first_half()
    match_page.play_first_half()
    match_page.start_second_half(OPPONENT_TEAM_IDENTIFIER)
    match_page.play_second_half()
    match_page.finish_match_and_review_tabs(OPPONENT_TEAM_IDENTIFIER)
