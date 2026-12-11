#The app can log in with any user, 
# but the logged-in user must have a Handball team. eg: user.112 login

import pytest   
from appium.webdriver.common.appiumby import AppiumBy

from pages.football_play_page import FootballPlayPage
from utils.football_play_texts import FootballPlayTexts as Texts


OPPONENT_TEAM_SEARCH = "10"
OPPONENT_TEAM_IDENTIFIER = "10"
MATCH_DURATION_MINUTES = "45"
VENUE_SEARCH = "stbc"
VENUE_EXPECTED_LOCATION = "Kalluru, Kurnool"


class HandballPlayPage(FootballPlayPage):
    PLAY_BUTTON = (AppiumBy.ACCESSIBILITY_ID, "Play\nPlay")
    HANDBALL_CARD = (
        AppiumBy.XPATH,
        '//android.widget.ImageView[@content-desc="Handball"]',
    )
    FOOTBALL_CARD = HANDBALL_CARD

    def _football_is_in_safe_area(self, scroll_top, navigation_top):
        navigation_height = self.driver.find_element(*self.PLAY_BUTTON).rect["height"]
        return super()._football_is_in_safe_area(
            scroll_top,
            navigation_top - navigation_height,
        )

    def _opponent_team_locator(self, team_identifier):
        return (
            AppiumBy.XPATH,
            "//*[@clickable='true' and contains(@content-desc, '%s') "
            "and contains(translate(normalize-space(@content-desc), '%s', '%s'), %s)]"
            % (
                Texts.TEAM_MEMBERS_MARKER,
                Texts.ASCII_UPPERCASE,
                Texts.ASCII_LOWERCASE,
                self._xpath_literal(team_identifier.casefold()),
            ),
        )


@pytest.mark.destructive
def test_handball_match_can_be_created(driver):
    match_page = HandballPlayPage(driver)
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

    venue = match_page.select_venue(VENUE_SEARCH, VENUE_EXPECTED_LOCATION)
    assert VENUE_EXPECTED_LOCATION.casefold() in venue.casefold(), (
        Texts.VENUE_NOT_SELECTED
    )

    assert match_page.submit_match(), Texts.CREATE_MATCH_NOT_CONFIRMED
