#The app can log in with any user, 
# but the logged-in user must have a Handball team. eg: user.66 login

import time
from datetime import datetime, timedelta

import pytest
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC

from pages.football_sch_page import FootballSchedulePage
from utils.configuration import AppiumConfiguration
from utils.football_sch_texts import FootballScheduleTexts as Texts
from utils.waits import wait_until


OPPONENT_TEAM_SEARCH = "702"
OPPONENT_TEAM_IDENTIFIER = "702"
MATCH_DURATION_MINUTES = "45"
VENUE_SEARCH = "stbc"
VENUE_EXPECTED_LOCATION = "Kalluru, Kurnool"
REFEREE_SEARCH = "737"
REFEREE_USER_IDENTIFIER = "user737"
SCORER_SEARCH = "Surendra"
SCORER_USER_IDENTIFIER = "surendra"


class BasketballSchedulePage(FootballSchedulePage):
    BASKETBALL_CARD = (
        AppiumBy.XPATH,
        '//android.widget.ImageView[@content-desc="Basketball"]',
    )

    def open_schedule_match_flow(self):
        self.driver.find_element(*self.PLAY_BUTTON).click()
        self._scroll_until_visible(self.BASKETBALL_CARD, "down", "Basketball")
        self.driver.find_element(*self.BASKETBALL_CARD).click()
        self.driver.find_element(*self.START_MATCH_BUTTON).click()
        self.driver.find_element(*self.SCHEDULE_LATER_CARD).click()
        self.driver.find_element(*self.CONTINUE_TO_SCHEDULE_BUTTON).click()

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

    @staticmethod
    def _official_locator(user_identifier, role):
        lowered_name = user_identifier.casefold()
        lowered_role = role.casefold()
        return (
            AppiumBy.XPATH,
            "//*[@clickable='true' and contains(translate(normalize-space(@content-desc), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), %s) and contains(translate(normalize-space(@content-desc), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), %s)]"
            % (
                FootballSchedulePage._xpath_literal(lowered_name),
                FootballSchedulePage._xpath_literal(lowered_role),
            ),
        )


@pytest.mark.destructive
def test_basketball_match_can_be_scheduled(driver):
    match_page = BasketballSchedulePage(driver)
    match_page.open_schedule_match_flow()
    match_page.select_gender()

    own_team = match_page.select_team(Texts.YOUR_SIDE)
    assert own_team, Texts.TEAM_SELECTION_NOT_CONFIRMED

    opponent_team = match_page.select_team(
        Texts.OPPONENT,
        search_term=OPPONENT_TEAM_SEARCH,
        team_identifier=OPPONENT_TEAM_IDENTIFIER,
    )
    assert OPPONENT_TEAM_IDENTIFIER in opponent_team.casefold(), (
        Texts.TEAM_SELECTION_NOT_CONFIRMED
    )

    match_page.select_player_format()
    duration = match_page.set_duration(MATCH_DURATION_MINUTES)
    assert duration == MATCH_DURATION_MINUTES, Texts.DURATION_NOT_ACCEPTED

    now = datetime.now().astimezone()
    match_start = now + timedelta(minutes=30)
    if match_start.second or match_start.microsecond:
        match_start = (match_start + timedelta(minutes=1)).replace(
            second=0,
            microsecond=0,
        )
    actual_hour, actual_minute, expected_hour, period_selected = (
        match_page.set_match_start(match_start)
    )
    assert actual_hour == expected_hour and actual_minute == match_start.strftime("%M"), (
        Texts.MATCH_START_NOT_ACCEPTED
    )
    assert period_selected, Texts.MATCH_START_NOT_ACCEPTED

    venue = match_page.select_venue(VENUE_SEARCH, VENUE_EXPECTED_LOCATION)
    assert VENUE_EXPECTED_LOCATION.casefold() in venue.casefold(), (
        Texts.VENUE_NOT_SELECTED
    )

    referee = match_page.select_official(
        Texts.REFEREE,
        REFEREE_SEARCH,
        REFEREE_USER_IDENTIFIER,
    )
    assert REFEREE_USER_IDENTIFIER in referee, Texts.REFEREE_NOT_SELECTED

    scorer = match_page.select_official(
        Texts.SCORER,
        SCORER_SEARCH,
        SCORER_USER_IDENTIFIER,
    )
    assert SCORER_USER_IDENTIFIER in scorer.casefold(), Texts.SCORER_NOT_SELECTED

    assert match_page.submit_schedule(), Texts.SCHEDULE_CONFIRMATION_NOT_DISMISSED
