#The app can log in with any user, 
# but the logged-in user must have a kabbadi team. eg: user.212 login

import pytest   
from appium.webdriver.common.appiumby import AppiumBy

from pages.football_play_page import FootballPlayPage
from utils.football_play_texts import FootballPlayTexts as Texts


OPPONENT_TEAM_SEARCH = "190"
OPPONENT_TEAM_IDENTIFIER = "190"
MATCH_DURATION_MINUTES = "45"
VENUE_SEARCH = "stbc"
VENUE_EXPECTED_LOCATION = "Kalluru, Kurnool"


class KabbadiPlayPage(FootballPlayPage):
    KABBADI_CARD = (
        AppiumBy.XPATH,
        "//android.widget.ImageView[translate(@content-desc, '%s', '%s')='kabaddi']"
        % (Texts.ASCII_UPPERCASE, Texts.ASCII_LOWERCASE),
    )
    FOOTBALL_CARD = KABBADI_CARD

    def _opponent_team_locator(self, team_identifier):
        identifier = self._xpath_literal(team_identifier.casefold())
        team_type = self._xpath_literal("kabaddi team")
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


@pytest.mark.destructive
def test_kabbadi_match_can_be_created(driver):
    match_page = KabbadiPlayPage(driver)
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
