# The app can log in with any user,
# but the logged-in user must have a Tug of War team.

import pytest

from selenium.webdriver.support import expected_conditions as EC

from pages.page_tug_of_war import TugOfWarPlayPage, TugOfWarScorePage
from utils.tug_of_war_texts import TugOfWarTexts as Texts
from utils.waits import wait_until


@pytest.mark.destructive
def test_tug_of_war_match_can_be_created(driver):
    match_page = TugOfWarPlayPage(driver)
    match_page.activate_app()

    match_page.open_play_now_flow()
    match_page.select_gender()

    own_team = match_page.select_team(Texts.YOUR_SIDE)
    assert own_team, Texts.TEAM_SELECTION_FAILED

    opponent_team = match_page.select_team(
        Texts.OPPONENT,
        search_term=Texts.OPPONENT_TEAM_SEARCH,
        team_identifier=Texts.OPPONENT_TEAM_IDENTIFIER,
    )
    assert Texts.OPPONENT_TEAM_IDENTIFIER.casefold() in opponent_team.casefold(), (
        Texts.TEAM_SELECTION_FAILED
    )

    venue = match_page.select_venue(
        Texts.VENUE_SEARCH,
        Texts.VENUE_EXPECTED_LOCATION,
    )
    assert Texts.VENUE_EXPECTED_LOCATION.casefold() in venue.casefold(), (
        Texts.VENUE_NOT_SELECTED
    )

    three_players = wait_until(
        match_page.driver,
        EC.element_to_be_clickable(match_page.THREE_PLAYERS),
    )
    three_players.click()

    wait_until(
        match_page.driver,
        EC.element_to_be_clickable(match_page.CREATE_MATCH_BUTTON),
    ).click()

    score_page = TugOfWarScorePage(match_page.driver)
    score_page.open_self_team_player_picker()
    score_page.select_self_team_players()
    score_page.confirm_self_lineup_and_open_opponent_player_picker(
        Texts.OPPONENT_TEAM_IDENTIFIER
    )
    score_page.select_opponent_team_players_and_set_scorer()
    score_page.complete_toss_setup(Texts.OPPONENT_TEAM_IDENTIFIER)
    score_page.start_live_pull_flow()
    score_page.finish_match_and_review_tabs(Texts.OPPONENT_TEAM_IDENTIFIER)
