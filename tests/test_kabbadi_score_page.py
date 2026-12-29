import time

import pytest
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC

from pages.kabbadi_score_page import (
    KabbadiScorePage,
    _scroll_until_visible,
    _slow_scroll_for,
    _slow_scroll_to_edge,
    _xpath_literal,
)
from utils.football_score_texts import FootballScoreTexts as FootballTexts
from utils.kabbadi_score_texts import KabbadiScoreTexts as Texts
from utils.waits import wait_until


OPPONENT_TEAM_SEARCH = "190"
OPPONENT_TEAM_IDENTIFIER = "190"
MATCH_DURATION_MINUTES = "45"
VENUE_SEARCH = "stbc"
VENUE_EXPECTED_LOCATION = "Kalluru, Kurnool"


@pytest.mark.destructive
def test_kabbadi_match_can_be_created(driver, capsys):
    match_page = KabbadiScorePage(driver)
    setup = match_page.prepare_match(
        opponent_team_search=OPPONENT_TEAM_SEARCH,
        opponent_team_identifier=OPPONENT_TEAM_IDENTIFIER,
        match_duration_minutes=MATCH_DURATION_MINUTES,
        venue_search=VENUE_SEARCH,
        venue_expected_location=VENUE_EXPECTED_LOCATION,
    )

    assert setup.own_team, Texts.TEAM_SELECTION_FAILED
    assert OPPONENT_TEAM_IDENTIFIER in setup.opponent_team.casefold(), (
        Texts.TEAM_SELECTION_FAILED
    )
    assert setup.duration == MATCH_DURATION_MINUTES, Texts.DURATION_NOT_ACCEPTED
    assert VENUE_EXPECTED_LOCATION.casefold() in setup.venue.casefold(), (
        Texts.VENUE_NOT_SELECTED
    )
    assert setup.submitted, Texts.MATCH_CONFIRMATION_NOT_DISMISSED

    with capsys.disabled():
        print("Starting the Kabaddi live-score workflow.")
        match_page.complete_live_score_flow()
        print(
            "Kabaddi 2nd Half setup: waiting 5 seconds after clicking "
            "the Red card button."
        )
        time.sleep(5)
        print(
            "Kabaddi 2nd Half setup: completed 5-second wait after clicking "
            "the Red card button."
        )
        print(
            "Kabaddi 2nd Half setup: scrolling upward until the screen "
            "reaches the top."
        )
        _slow_scroll_to_edge(
            driver,
            "up",
            "Kabaddi 2nd Half",
        )
        print(
            "Kabaddi 2nd Half setup: reached the top of the screen."
        )
        end_locator = (AppiumBy.ACCESSIBILITY_ID, Texts.END)
        wait_until(
            driver,
            EC.visibility_of_element_located(end_locator),
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(end_locator),
        ).click()
        print("Kabaddi 2nd Half setup: clicked End.")

        end_period_locators = (
            (AppiumBy.ACCESSIBILITY_ID, Texts.END_PERIOD),
            (
                AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().text("%s")' % Texts.END_PERIOD,
            ),
            (
                AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().description("%s")' % Texts.END_PERIOD,
            ),
        )
        end_period_confirmed = False
        for locator in end_period_locators:
            try:
                confirmation = wait_until(
                    driver,
                    EC.element_to_be_clickable(locator),
                    timeout=10,
                )
                confirmation.click()
                end_period_confirmed = True
                print("Kabaddi 2nd Half setup: clicked End period.")
                break
            except TimeoutException:
                continue
        if not end_period_confirmed:
            raise TimeoutException(
                FootballTexts.END_PERIOD_CONFIRMATION_NOT_VISIBLE
            )

        finish_match_locator = (
            AppiumBy.ACCESSIBILITY_ID,
            FootballTexts.FINISH_MATCH,
        )
        print("Kabaddi finish match: scrolling down until Finish Match is visible.")
        _scroll_until_visible(
            driver,
            finish_match_locator,
            FootballTexts.FINISH_MATCH,
            "down",
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(finish_match_locator),
        ).click()
        print("Kabaddi finish match: clicked Finish Match.")
        wait_until(
            driver,
            EC.element_to_be_clickable(finish_match_locator),
        ).click()
        print("Kabaddi finish match: confirmed Finish Match.")

        def click_tab(description):
            tab_locator = (
                AppiumBy.XPATH,
                "//android.view.View[@content-desc=%s]"
                % _xpath_literal(description),
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(tab_locator),
            ).click()

        click_tab(FootballTexts.INFO_TAB)
        print("Kabaddi review tabs: opened Info tab.")
        _slow_scroll_to_edge(driver, "down", FootballTexts.INFO_LABEL)
        _slow_scroll_to_edge(driver, "up", FootballTexts.INFO_LABEL)

        click_tab(FootballTexts.SUMMARY_TAB)
        print("Kabaddi review tabs: opened Summary tab.")
        _slow_scroll_to_edge(driver, "down", FootballTexts.SUMMARY_LABEL)
        _slow_scroll_to_edge(driver, "up", FootballTexts.SUMMARY_LABEL)

        click_tab(FootballTexts.SQUADS_TAB)
        print("Kabaddi review tabs: opened Squads tab.")
        _slow_scroll_for(driver, "up", 5)
        _slow_scroll_for(driver, "down", 2)

        opponent_team_locator = match_page._opponent_lineup_locator()
        wait_until(
            driver,
            EC.element_to_be_clickable(opponent_team_locator),
        ).click()
        print("Kabaddi review tabs: selected opponent team on Squads tab.")
        _slow_scroll_for(driver, "down", 5)
        _slow_scroll_for(driver, "up", 2)

        close_popup_matches = driver.find_elements(
            AppiumBy.ACCESSIBILITY_ID,
            FootballTexts.CLOSE,
        )
        if close_popup_matches and close_popup_matches[0].is_displayed():
            close_popup_matches[0].click()
            time.sleep(1)
            print("Kabaddi review tabs: closed popup.")

        logs_tab_locator = (
            AppiumBy.XPATH,
            "//android.view.View[@content-desc=%s]"
            % _xpath_literal(FootballTexts.LOGS_TAB),
        )
        logs_fallback_locator = (
            AppiumBy.XPATH,
            "//*[@clickable='true' and "
            "contains(normalize-space(@content-desc), %s)]"
            % _xpath_literal(FootballTexts.LOGS_LABEL),
        )
        logs_clicked = False
        for _ in range(8):
            for locator in (logs_tab_locator, logs_fallback_locator):
                for element in driver.find_elements(*locator):
                    if element.is_displayed():
                        element.click()
                        logs_clicked = True
                        break
                if logs_clicked:
                    break
            if logs_clicked:
                break
            horizontal_scroll_views = driver.find_elements(
                AppiumBy.CLASS_NAME,
                "android.widget.HorizontalScrollView",
            )
            if horizontal_scroll_views:
                driver.execute_script(
                    "mobile: scrollGesture",
                    {
                        "elementId": horizontal_scroll_views[0].id,
                        "direction": "right",
                        "percent": 0.65,
                        "speed": 300,
                    },
                )
                time.sleep(0.25)
        if not logs_clicked:
            raise TimeoutException(FootballTexts.LOGS_TAB_NOT_VISIBLE)
        print("Kabaddi review tabs: opened Logs tab.")
        _slow_scroll_for(driver, "up", 5)
        _slow_scroll_for(driver, "down", 2)

        click_tab(FootballTexts.PHOTOS_TAB)
        print("Kabaddi review tabs: opened Photos tab.")
        _slow_scroll_for(driver, "up", 5)
        _slow_scroll_for(driver, "down", 2)

        click_tab(FootballTexts.SUMMARY_TAB)
        print("Kabaddi review tabs: returned to Summary tab.")
        like_icon_locator = (
            AppiumBy.XPATH,
            "//android.view.View[@content-desc=%s]"
            % _xpath_literal(FootballTexts.LIKE_COUNT),
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(like_icon_locator),
        ).click()
        print("Kabaddi review tabs: clicked Like icon.")

        print("Kabaddi live-score workflow completed.")
