#The app can log in with any user, 
# but the logged-in user must have a Handball team. eg: user.66 login

import pytest
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC

from pages.football_play_page import FootballPlayPage
from utils.basketball_play_texts import BasketballPlayTexts as Texts
from utils.waits import wait_until


OPPONENT_TEAM_SEARCH = "702"
OPPONENT_TEAM_IDENTIFIER = "702"
MATCH_DURATION_MINUTES = "45"
VENUE_SEARCH = "stbc"
VENUE_EXPECTED_LOCATION = "Kalluru, Kurnool"


class BasketballPlayPage(FootballPlayPage):
    BASKETBALL_CARD = (
        AppiumBy.XPATH,
        '//android.widget.ImageView[@content-desc="%s"]' % Texts.BASKETBALL,
    )
    FOOTBALL_CARD = BASKETBALL_CARD

    def _opponent_team_locator(self, team_identifier):
        identifier = self._xpath_literal(team_identifier.casefold())
        team_type = self._xpath_literal("basketball team")
        return (
            AppiumBy.XPATH,
            "//*[@clickable='true' and "
            "contains(translate(normalize-space(@content-desc), '%s', '%s'), %s) "
            "and contains(translate(normalize-space(@content-desc), '%s', '%s'), %s)]"
            % (
                Texts.ASCII_UPPERCASE,
                Texts.ASCII_LOWERCASE,
                identifier,
                Texts.ASCII_UPPERCASE,
                Texts.ASCII_LOWERCASE,
                team_type,
            ),
        )

    def ensure_home_ready_for_basketball(self):
        if self.driver.find_elements(*self.HOME_NAVIGATION):
            return
        if self.driver.find_elements(*self.PLAY_BUTTON):
            return

        if self.driver.find_elements(*self.LOGIN_TITLE):
            demo = self.driver.find_elements(*self.DEMO_ACCOUNT_BUTTON)
            if demo:
                wait_until(
                    self.driver,
                    EC.element_to_be_clickable(self.DEMO_ACCOUNT_BUTTON),
                ).click()
            return

        if self.driver.find_elements(*self.SIGN_IN_BUTTON):
            wait_until(
                self.driver,
                EC.element_to_be_clickable(self.SIGN_IN_BUTTON),
            ).click()
            try:
                wait_until(
                    self.driver,
                    EC.element_to_be_clickable(self.DEMO_ACCOUNT_BUTTON),
                    10,
                ).click()
            except TimeoutException:
                pass
            return

        wait_until(
            self.driver,
            EC.presence_of_element_located(self.HOME_NAVIGATION),
            15,
        )


@pytest.mark.destructive
def test_basketball_match_can_be_created(driver):
    match_page = BasketballPlayPage(driver)
    match_page.activate_app()
    match_page.ensure_home_ready_for_basketball()

    match_page.open_play_now_flow()
    match_page.select_gender()

    own_team = match_page.select_team(Texts.YOUR_SIDE)
    assert own_team, Texts.TEAM_SELECTION_FAILED

    opponent_team = match_page.select_team(
        Texts.OPPONENT,
        search_term=OPPONENT_TEAM_SEARCH,
        team_identifier=OPPONENT_TEAM_IDENTIFIER,
    )
    # After searching for 702, click the matching team from the search results, then
    # continue with the same remaining flow as FOOTBALL_PLAY.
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
