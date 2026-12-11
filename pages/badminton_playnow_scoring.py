"""Page object for scoring a scheduled badminton set match."""

from __future__ import annotations

import logging
import re
from xml.etree import ElementTree

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.configuration import get_short_wait_timeout_seconds, get_wait_timeout_seconds

LOGGER = logging.getLogger(__name__)


class BadmintonPlayNowScoring:
    """Start, score, and finish the first scheduled set match."""

    PLAY_NOW_SET_SCORE = 7
    PLAY_NOW_OPPONENT_SCORE = 3
    PRO_MODE_POINTS_PER_SIDE = 2
    PRO_SERVICE_FAULT_IS_SIDE_OUT = False
    END_SET_CONFIRMATION_ATTEMPTS = 3
    START_PLAYING_SCROLL_ATTEMPTS = 10

    PROFILE_ICON_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("U")'),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().className("android.widget.ImageView").clickable(true).instance(0)',
        ),
    )
    MY_MATCHES_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("My Matches")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("My Matches")'),
    )
    SCHEDULED_TAB = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Scheduled\\nTab 3 of 4")',
    )
    SCHEDULED_TAB_LOCATORS = (
        SCHEDULED_TAB,
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("Scheduled")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("SCHEDULED")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Scheduled")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("SCHEDULED")'),
    )
    UPCOMING_TAB_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("Upcoming")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("UPCOMING")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Upcoming")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("UPCOMING")'),
    )
    PROPOSED_TAB_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("Proposed")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("PROPOSED")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("Proposed")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("PROPOSED")'),
    )
    START_PLAYING = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Start Playing").instance(0)',
    )
    SCHEDULED_MATCH_ACTION_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Go For Toss")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Go For Toss")'),
        START_PLAYING,
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Start Playing")'),
    )
    REFRESH = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.view.View").instance(8)',
    )
    SELECT_SCORER = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Select Scorer")')
    SELECT_SCORER_LOCATORS = (
        SELECT_SCORER,
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Select scorer")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select scorer")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select Scorer")'),
    )
    SELF_SCORER = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("U\\nuser27")')
    CONFIRM = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("CONFIRM")')
    OK = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Ok")')
    GO_FOR_TOSS = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Go For Toss")')
    GO_FOR_TOSS_LOCATORS = (
        GO_FOR_TOSS,
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Go for toss")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Go For Toss")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Go for toss")'),
    )
    SELF_SCORER_CURRENT_LOCATORS = (
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().className("android.widget.ImageView").descriptionContains("You")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().clickable(true).descriptionContains("You")',
        ),
    )
    SET_AS_SCORER_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Set as scorer")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Set as scorer")'),
    )
    FLIP_COIN = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Flip Coin")')
    START_SCORE_PLAYING = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Start Playing")')
    START_SCORE_PLAYING_LOCATORS = (
        START_SCORE_PLAYING,
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Start Playing")'),
    )
    SCORE_TAB_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Score")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("Score")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Score")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("Score")'),
    )
    INFO_TAB_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Info")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("Info")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Info")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("Info")'),
    )
    LIVE_TAB = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("LIVE\\nTab 2 of 6")')
    SUMMARY_TAB = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("SUMMARY\\nTab 1 of 6")')
    SCOREBOARD_TAB = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("SCOREBOARD\\nTab 3 of 6")')
    LOGS_TAB = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("LOGS\\nTab 4 of 6")')
    SQUAD_TAB = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("SQUAD\\nTab 5 of 6")')
    PHOTOS_TAB = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("PHOTOS\\nTab 6 of 6")')
    SCORE_DROPDOWN = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("1").instance(0)')
    SCORE_ONE_OPTION = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("1").instance(1)')
    PLAY_SCORE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.view.View").instance(19)',
    )
    REMOVE_SELF_POINT = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.widget.Button").instance(2)',
    )
    ADD_SELF_POINT = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.widget.Button").instance(3)',
    )
    REMOVE_OPPONENT_POINT = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.widget.Button").instance(4)',
    )
    ADD_OPPONENT_POINT = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.widget.Button").instance(5)',
    )
    RESET_SET = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.view.View").instance(16)',
    )
    FINISH_MATCH_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Finish match")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Finish match")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Finish Match")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Finish Match")'),
    )
    CONFIRM_FINISH_MATCH_LOCATORS = FINISH_MATCH_LOCATORS
    SET_TWO_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Set 2")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Set 2")'),
    )
    START_SET_TWO_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Start set 2")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Start set 2")'),
    )
    START_SET_ONE_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Start set 1")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Start set 1")'),
    )
    QUICK_MODE_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Quick")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Quick")'),
    )
    PRO_MODE_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Pro")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Pro")'),
    )
    RESUME_MATCH_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Resume")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Resume")'),
    )
    SERVE_IN_RALLY_LOCATORS = (
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().descriptionContains("Serve in")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().descriptionContains("Rally goes on")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().textContains("Serve in")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().textContains("Rally goes on")',
        ),
    )
    MATCH_SETTINGS_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.widget.Button").instance(2)',
    )
    SETTINGS_CANCEL_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Cancel")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Cancel")'),
    )
    CLOSE_MATCH_TOOLS_LOCATORS = (
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().description("Close match tools")',
        ),
    )
    ACE_POINT_LOCATORS = (
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().description("Ace\nPoint")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().text("Ace")',
        ),
    )
    SERVICE_FAULT_POINT_TO_THEM_LOCATORS = (
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().description("Service fault\nPoint to them")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().text("Service fault")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().descriptionContains("Serve error")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().textContains("Serve error")',
        ),
    )
    PLAY_NOW_SUMMARY_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Summary")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("Summary")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Summary")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("Summary")'),
    )
    PLAY_NOW_TIMELINE_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("Timeline")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("Timeline")'),
    )
    PLAY_NOW_STATS_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("Stats")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("STATS")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("Stats")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("STATS")'),
    )
    PLAY_NOW_SQUADS_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("Squad")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("SQUAD")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("Squad")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("SQUAD")'),
    )
    PLAY_NOW_LOGS_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("Logs")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("LOGS")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("Logs")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("LOGS")'),
    )
    PLAY_NOW_PHOTOS_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("Photos")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("PHOTOS")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("Photos")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("PHOTOS")'),
    )
    UPLOAD_PHOTOS_LOCATORS = (
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().descriptionContains("Upload Photos")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().textContains("Upload Photos")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().descriptionContains("Upload Image")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().textContains("Upload Image")',
        ),
    )
    END_SET_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("End set")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("End set")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("End set")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("End set")'),
    )
    CONFIRM_END_SET_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("End set")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("End set")'),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().description("End set early")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().text("End set early")',
        ),
    )
    KEEP_PLAYING_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Keep playing")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Keep playing")'),
    )
    CANCEL_END_SET_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Cancel")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Cancel")'),
    )
    UNDO_POINT_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("Undo point")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Undo point")'),
    )
    ADD_POINT_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("Point")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Point")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("point")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("point")'),
    )

    TOSS_WINNER_LOCATORS = [
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Self")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Opponent")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Self")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Opponent")'),
    ]
    TOSS_CHOICE_LOCATORS = [
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("Serve")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("Court")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Serve")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Court")'),
    ]

    def __init__(self, driver, timeout: float | None = None):
        self.driver = driver
        self.timeout = get_wait_timeout_seconds() if timeout is None else timeout
        self.wait = WebDriverWait(driver, self.timeout)
        # This flow makes the signed-in user the scorer and awards that side both
        # sets.  Keep the name as data rather than hard-coding it into result
        # assertions, so a different test account can use the same flow.
        self.winner_name: str | None = None
        self.player_names: set[str] = set()
        self.is_doubles = False
        self._scorer_side_index: int | None = None

    def _click(self, locator) -> None:
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def _visible(self, locator) -> bool:
        return any(
            element.is_displayed() and element.is_enabled()
            for element in self.driver.find_elements(*locator)
        )

    def _click_first(self, locators, message: str) -> None:
        for locator in locators:
            try:
                WebDriverWait(self.driver, get_short_wait_timeout_seconds()).until(
                    EC.element_to_be_clickable(locator)
                ).click()
                return
            except TimeoutException:
                continue
        raise TimeoutException(message)

    def _click_first_while_scrolling(self, locators, message: str) -> None:
        """Find a visible control by checking the current view and scrolling."""
        window = self.driver.get_window_size()
        x = window["width"] // 2
        root = ElementTree.fromstring(self.driver.page_source)
        scroll_view = next(
            (
                element
                for element in root.iter()
                if element.attrib.get("class") == "android.widget.ScrollView"
                and element.attrib.get("displayed", "true").lower() == "true"
            ),
            None,
        )
        if scroll_view is not None:
            bounds = re.fullmatch(
                r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                scroll_view.attrib.get("bounds", ""),
            )
        else:
            bounds = None
        if bounds:
            _, scroll_top, _, scroll_bottom = map(int, bounds.groups())
            scroll_top = max(0, scroll_top)
            scroll_bottom = min(
                window["height"],
                scroll_bottom,
            )
        else:
            scroll_top = int(window["height"] * 0.35)
            scroll_bottom = int(window["height"] * 0.90)

        scroll_height = scroll_bottom - scroll_top
        start_y = scroll_top + int(scroll_height * 0.30)
        end_y = scroll_top + int(scroll_height * 0.70)
        swipe_directions = (
            (start_y, end_y),
            (end_y, start_y),
        )
        for start_y, end_y in swipe_directions:
            for attempt in range(6):
                for locator in locators:
                    for element in self.driver.find_elements(*locator):
                        if element.is_displayed() and element.is_enabled():
                            element.click()
                            return
                if attempt < 5:
                    self.driver.swipe(x, start_y, x, end_y, 450)
        raise TimeoutException(message)

    def _click_start_playing(self) -> None:
        """Scroll down the toss screen until the enabled Start Playing button is visible."""
        window = self.driver.get_window_size()
        x = window["width"] // 2
        start_y = int(window["height"] * 0.80)
        end_y = int(window["height"] * 0.30)

        for attempt in range(self.START_PLAYING_SCROLL_ATTEMPTS):
            for locator in self.START_SCORE_PLAYING_LOCATORS:
                for element in self.driver.find_elements(*locator):
                    if element.is_displayed() and element.is_enabled():
                        element.click()
                        return
            if attempt < self.START_PLAYING_SCROLL_ATTEMPTS - 1:
                self.driver.swipe(x, start_y, x, end_y, 450)
        raise TimeoutException(
            "Start Playing control was not visible and enabled after scrolling down"
        )

    def _select_toss_preference(self) -> None:
        """Select a toss preference and wait for the app to enable Start Playing."""
        if self._toss_preference_is_selected(self.driver.page_source):
            return

        window = self.driver.get_window_size()
        x = window["width"] // 2
        safe_bottom = int(window["height"] * 0.95)
        swipe_directions = (
            (int(window["height"] * 0.80), int(window["height"] * 0.30)),
            (int(window["height"] * 0.30), int(window["height"] * 0.80)),
        )
        for start_y, end_y in swipe_directions:
            for attempt in range(6):
                needs_scroll = False
                for locator in self.TOSS_CHOICE_LOCATORS:
                    for element in self.driver.find_elements(*locator):
                        if not element.is_displayed() or not element.is_enabled():
                            continue
                        bounds = element.rect
                        if (
                            bounds["y"] < 0
                            or bounds["y"] + bounds["height"] >= safe_bottom
                        ):
                            needs_scroll = True
                            break
                        self.driver.execute_script(
                            "mobile: clickGesture",
                            {
                                "x": bounds["x"] + bounds["width"] // 2,
                                "y": bounds["y"] + bounds["height"] // 2,
                            },
                        )
                        self.wait.until(
                            lambda _driver: (
                                "toss result" in self.driver.page_source.casefold()
                                or self._toss_preference_is_selected(
                                    self.driver.page_source
                                )
                                or any(
                                    element.is_enabled()
                                    for start_locator in self.START_SCORE_PLAYING_LOCATORS
                                    for element in self.driver.find_elements(*start_locator)
                                )
                            ),
                            "Toss preference selection was not confirmed",
                        )
                        return
                    if needs_scroll:
                        break
                if attempt < 5 or needs_scroll:
                    self.driver.swipe(x, start_y, x, end_y, 450)
        raise TimeoutException("Serve or court selection was not visible and enabled")

    @staticmethod
    def _toss_preference_is_selected(source: str) -> bool:
        try:
            root = ElementTree.fromstring(source)
        except ElementTree.ParseError:
            return False

        for node in root.iter():
            label = node.attrib.get("content-desc", "") or node.attrib.get("text", "")
            if label.casefold() not in {"court", "serve"}:
                continue
            if any(
                child is not node
                and child.attrib.get("class") == "android.widget.CheckBox"
                and child.attrib.get("checked") == "true"
                for child in node.iter()
            ):
                return True
        return False

    def _click_go_for_toss(self) -> None:
        """Scroll down the match list until the first enabled Go For Toss button is visible."""
        window = self.driver.get_window_size()
        x = window["width"] // 2
        start_y = int(window["height"] * 0.80)
        end_y = int(window["height"] * 0.30)

        for attempt in range(self.START_PLAYING_SCROLL_ATTEMPTS):
            for locator in self.GO_FOR_TOSS_LOCATORS:
                for element in self.driver.find_elements(*locator):
                    if element.is_displayed() and element.is_enabled():
                        element.click()
                        return
            if attempt < self.START_PLAYING_SCROLL_ATTEMPTS - 1:
                self.driver.swipe(x, start_y, x, end_y, 450)
        raise TimeoutException(
            "Go For Toss control was not visible and enabled after scrolling down"
        )

    def _scoring_screen_is_open(self) -> bool:
        """Check for the score tabs exposed after starting a match."""
        return any(
            self._visible(locator)
            for locator in self.SCORE_TAB_LOCATORS
            + (self.LIVE_TAB,)
        ) or "match id" in self.driver.page_source.casefold()

    def _select_toss_winner(self) -> None:
        winner_controls = [
            locator
            for locator in self.TOSS_WINNER_LOCATORS
            if self._visible(locator)
        ]
        if winner_controls:
            self._click_first(winner_controls, "Toss winner selection not found")
            return

        if not self.winner_name:
            self._remember_match_people()
        winner_name = self.winner_name
        candidates = self.driver.find_elements(
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().clickable(true)',
        )
        winner = None
        labeled_cards = []
        for element in candidates:
            try:
                label = element.text or element.get_attribute("content-desc") or ""
                if label and element.is_displayed() and element.is_enabled():
                    bounds = element.rect
                    if "x" in bounds:
                        labeled_cards.append((bounds["x"], element))
                if (
                    winner_name
                    and winner_name.casefold() in label.casefold()
                    and element.is_displayed()
                    and element.is_enabled()
                ):
                    if winner is None or element.rect["y"] > winner.rect["y"]:
                        winner = element
            except StaleElementReferenceException:
                continue
        if (
            winner is None
            and "who won the toss?" in self.driver.page_source.casefold()
            and len(labeled_cards) == 2
        ):
            # Team cards may show team names instead of the selected scorer's username.
            winner = min(labeled_cards, key=lambda card: card[0])[1]
            self._scorer_side_index = 0
            LOGGER.info(
                "Toss cards did not match the scorer name; selecting the first side"
            )
        if winner is None:
            raise TimeoutException(
                "Toss winner selection did not expose the scorer's player card"
            )
        if len(labeled_cards) == 2:
            ordered_cards = sorted(labeled_cards, key=lambda card: card[0])
            self._scorer_side_index = next(
                (
                    side_index
                    for side_index, (_, card) in enumerate(ordered_cards)
                    if card == winner
                ),
                self._scorer_side_index,
            )
        winner.click()

    def _click_tab_while_scrolling_horizontally(self, locators, message: str) -> None:
        """Find a result tab, scrolling the horizontal tab strip when necessary."""
        window = self.driver.get_window_size()
        tab_y = round(window["height"] * 0.25)
        try:
            root = ElementTree.fromstring(self.driver.page_source)
            for node in root.iter():
                label = node.attrib.get("content-desc", "") or node.attrib.get("text", "")
                bounds = re.fullmatch(
                    r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                    node.attrib.get("bounds", ""),
                )
                if (
                    bounds
                    and node.attrib.get("displayed", "true").lower() == "true"
                    and "tab " in label.casefold()
                ):
                    tab_y = (int(bounds.group(2)) + int(bounds.group(4))) // 2
                    break
        except ElementTree.ParseError as exc:
            raise AssertionError("Could not read the result tab strip") from exc

        for start_x, end_x in (
            (round(window["width"] * 0.85), round(window["width"] * 0.2)),
            (round(window["width"] * 0.2), round(window["width"] * 0.85)),
        ):
            for attempt in range(6):
                for locator in locators:
                    for element in self.driver.find_elements(*locator):
                        if element.is_displayed() and element.is_enabled():
                            element.click()
                            return
                if attempt < 5:
                    self.driver.swipe(start_x, tab_y, end_x, tab_y, 400)
        raise TimeoutException(message)

    def open_first_scheduled_match(self) -> None:
        """Open the first match's toss flow in Upcoming, falling back to Proposed."""
        source = self.driver.page_source.casefold()
        if "match confirmation" in source or "match toss" in source:
            return
        already_on_matches = (
            "scheduled" in source
            and any(self._visible(locator) for locator in self.UPCOMING_TAB_LOCATORS)
        )
        if not already_on_matches:
            self._click_first(self.PROFILE_ICON_LOCATORS, "Profile icon")
            self._click_first(self.MY_MATCHES_LOCATORS, "My Matches")

        self._click_first(self.UPCOMING_TAB_LOCATORS, "Upcoming tab in My Matches")
        try:
            self._click_go_for_toss()
        except TimeoutException:
            self._click_first(
                self.PROPOSED_TAB_LOCATORS,
                "Proposed tab in My Matches",
            )
            self._click_go_for_toss()

    def confirm_scorer(self) -> None:
        """Refresh the confirmation page and select the logged-in scorer."""
        source = self.driver.page_source.casefold()
        if "match toss" in source:
            self._remember_match_people()
            return
        if any(self._visible(locator) for locator in self.SELECT_SCORER_LOCATORS):
            self._click_first(
                self.SELECT_SCORER_LOCATORS,
                "Select scorer control",
            )
            self.wait.until(lambda _driver: "choose the scorer" in self.driver.page_source.casefold())

            scorer = None
            scorer_label = ""
            for locator in self.SELF_SCORER_CURRENT_LOCATORS:
                scorer = next(
                    (
                        element
                        for element in self.driver.find_elements(*locator)
                        if element.is_displayed() and element.is_enabled()
                    ),
                    None,
                )
                if scorer:
                    scorer_label = (
                        scorer.text or scorer.get_attribute("content-desc") or ""
                    )
                    break
            if scorer is None:
                raise TimeoutException("The signed-in user was not available in the scorer list")

            username = re.search(r"user[\w.-]+", scorer_label, re.IGNORECASE)
            if username:
                self.winner_name = username.group(0)
            scorer.click()
            self._click_first(self.SET_AS_SCORER_LOCATORS, "Set as scorer")
            self.wait.until(
                lambda _driver: "choose the scorer" not in self.driver.page_source.casefold()
            )
            self._remember_match_people()
            return

        if (
            "scorer starts the score" in source
            or "scorer starts the match" in source
            or "now the scorer" in source
        ):
            self._remember_match_people()
            return

        if any(self._visible(locator) for locator in self.GO_FOR_TOSS_LOCATORS):
            self._remember_match_people()
            return

        self._click(self.REFRESH)
        self._click_first(self.SELECT_SCORER_LOCATORS, "Select Scorer")
        self._click(self.SELF_SCORER)
        selected_scorer = re.search(r"user[\w.-]+", self.SELF_SCORER[1], flags=re.IGNORECASE)
        if selected_scorer:
            self.winner_name = selected_scorer.group(0)
        self._remember_match_people()
        self._click(self.CONFIRM)
        self._click(self.OK)
        self._click(self.GO_FOR_TOSS)

    def _toss_winner_screen_is_open(self) -> bool:
        source = self.driver.page_source.casefold()
        return any(
            marker in source for marker in ("coin flipped", "what did ", "toss result")
        ) or any(self._visible(locator) for locator in self.TOSS_WINNER_LOCATORS)

    def complete_toss(self) -> None:
        """Flip the coin, choose either winner and serve/court, then start."""
        source = self.driver.page_source.casefold()
        if "match toss" in source:
            if any(self._visible(locator) for locator in self.GO_FOR_TOSS_LOCATORS):
                self._click_first(self.GO_FOR_TOSS_LOCATORS, "Go For Toss")
                source = self.driver.page_source.casefold()
            if "what did " not in source and "toss result" not in source:
                if "coin flipped" not in source:
                    self._click(self.FLIP_COIN)
                    self.wait.until(
                        lambda _driver: self._toss_winner_screen_is_open(),
                        "Toss winner controls did not appear after flipping the coin",
                    )
                    source = self.driver.page_source.casefold()

                if "what did " not in source and "toss result" not in source:
                    self._select_toss_winner()
                    source = self.driver.page_source.casefold()

            if "toss result" not in source:
                self._select_toss_preference()
            self._click_start_playing()
            self.wait.until(lambda _driver: self._scoring_screen_is_open())
            return

        if any(self._visible(locator) for locator in self.GO_FOR_TOSS_LOCATORS):
            self._click_first(self.GO_FOR_TOSS_LOCATORS, "Go For Toss")
        self._click(self.FLIP_COIN)
        self.wait.until(
            lambda _driver: self._toss_winner_screen_is_open(),
            "Toss winner controls did not appear after flipping the coin",
        )
        self._select_toss_winner()
        self._select_toss_preference()
        self._click_start_playing()
        self.wait.until(lambda _driver: self._scoring_screen_is_open())

    def verify_info_ui_and_match_data(self) -> bool:
        """Ensure the score Info page contains visible UI and match information."""
        def info_page_is_open(_driver) -> bool:
            source = self.driver.page_source.casefold()
            return (
                "match id" in source
                and "date" in source
                and "time" in source
                and "venue" in source
            ) or ("info" in source and "match" in source)

        try:
            self.wait.until(
                lambda _driver: any(
                    self._visible(locator) for locator in self.INFO_TAB_LOCATORS
                )
                or info_page_is_open(_driver)
            )
        except TimeoutException:
            return False

        source = self.driver.page_source
        if any(self._visible(locator) for locator in self.INFO_TAB_LOCATORS):
            self._click_tab_while_scrolling_horizontally(
                self.INFO_TAB_LOCATORS,
                "Info tab",
            )

        try:
            self.wait.until(info_page_is_open)
        except TimeoutException:
            return False

        source = self.driver.page_source
        self._remember_match_people(source)
        self.is_doubles = self.is_doubles or "doubles" in source.lower()
        return True

    def open_live_scoring(self) -> None:
        """Open the current Score tab, or configure scoring in the legacy UI."""
        if any(self._visible(locator) for locator in self.SCORE_TAB_LOCATORS):
            self._click_first(self.SCORE_TAB_LOCATORS, "Score tab")
            return

        if "tab " in self.driver.page_source.casefold():
            self._click_tab_while_scrolling_horizontally(
                self.SCORE_TAB_LOCATORS,
                "Score tab",
            )
            return

        self._click(self.LIVE_TAB)
        self._click(self.SCORE_DROPDOWN)
        self._click(self.SCORE_ONE_OPTION)
        self._click(self.PLAY_SCORE)

    def _click_times(self, locator, times: int) -> None:
        for _ in range(times):
            self._click(locator)

    @staticmethod
    def _element_label(element) -> str:
        return " ".join(
            (
                getattr(element, "text", "") or "",
                element.get_attribute("content-desc") or "",
            )
        ).strip()

    @staticmethod
    def _username_locators(username: str):
        escaped = username.replace("\\", "\\\\").replace('"', '\\"')
        return (
            (AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().description("{escaped}")'),
        )

    @staticmethod
    def _side_name_locators(side_name: str, side_index: int, other_side_name: str):
        names = [side_name]
        parts = " ".join(side_name.split()).split()
        if (
            len(parts) > 1
            and len(parts[0]) == 1
            and parts[0].casefold() == parts[1][0].casefold()
        ):
            names.append(" ".join(parts[1:]))

        selectors = []
        same_label = side_name.strip().casefold() == other_side_name.strip().casefold()
        for name in dict.fromkeys(names):
            escaped = name.replace("\\", "\\\\").replace('"', '\\"')
            instance = f".instance({side_index})" if same_label else ""
            selectors.extend(
                (
                    f'new UiSelector().clickable(true).description("{escaped}"){instance}',
                    f'new UiSelector().clickable(true).text("{escaped}"){instance}',
                    f'new UiSelector().clickable(true).descriptionStartsWith("{escaped}\\n"){instance}',
                )
            )
        return tuple(
            (AppiumBy.ANDROID_UIAUTOMATOR, selector)
            for selector in dict.fromkeys(selectors)
        )

    def _click_point_for_player(
        self,
        username: str,
        *,
        side_index: int | None = None,
        undo: bool = False,
    ) -> None:
        """Click a point control by side order, or by name for legacy callers."""
        if side_index not in (None, 0, 1):
            raise ValueError("side_index must be 0 (top), 1 (bottom), or None")

        window = self.driver.get_window_size()
        live_score_marker = re.compile(
            r"\b\d+\s+sets?\s+\d+\b",
            flags=re.IGNORECASE,
        )
        for attempt in range(6):
            try:
                root = ElementTree.fromstring(self.driver.page_source)
                scroll_toward_top = True
                nodes = [
                    node
                    for node in root.iter()
                    if node.attrib.get("displayed", "true").lower() == "true"
                ]
                player_nodes = []
                for node in nodes:
                    label = " ".join(
                        (
                            node.attrib.get("text", "")
                            + " "
                            + node.attrib.get("content-desc", "")
                        ).split()
                    )
                    set_markers = list(live_score_marker.finditer(label))
                    if side_index is None:
                        username_match = re.search(
                            rf"(?<![\w.-]){re.escape(username)}(?![\w.-])",
                            label,
                            flags=re.IGNORECASE,
                        )
                        if (
                            not username_match
                            and username.casefold().startswith("user")
                        ):
                            username_alias = username[4:]
                            if username_alias:
                                username_match = re.search(
                                    rf"(?<![\w.-]){re.escape(username_alias)}(?![\w.-])",
                                    label,
                                    flags=re.IGNORECASE,
                                )
                        if not username_match:
                            continue
                        names = re.findall(
                            r"\buser[\w.-]+", label, flags=re.IGNORECASE
                        )
                        if username.casefold() not in {
                            name.casefold() for name in names
                        }:
                            names.append(username)
                            names.sort(
                                key=lambda name: (
                                    label.casefold().find(name.casefold())
                                    if label.casefold().find(name.casefold()) >= 0
                                    else username_match.start()
                                )
                            )
                        username_position = username_match.start()
                    else:
                        if len(set_markers) < 2:
                            continue
                        names = []
                        username_position = set_markers[side_index].start()
                    bounds = re.fullmatch(
                        r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                        node.attrib.get("bounds", ""),
                    )
                    if bounds:
                        left, top, right, bottom = map(int, bounds.groups())
                        player_nodes.append(
                            (
                                label,
                                names,
                                (left, top, right, bottom),
                                username_position,
                            )
                        )

                player_contexts = [
                    context
                    for context in player_nodes
                    if live_score_marker.search(context[0])
                ]
                if not player_contexts:
                    player_contexts = [
                        context
                        for context in player_nodes
                        if context[2][3] - context[2][1] < window["height"]
                    ]
                if player_contexts:
                    label, player_order, player_bounds, username_position = min(
                        player_contexts,
                        key=lambda context: (
                            context[2][2] - context[2][0]
                        )
                        * (context[2][3] - context[2][1]),
                    )
                    controls = []
                    undo_controls = []
                    for node in nodes:
                        control_label = " ".join(
                            (node.attrib.get("text", ""), node.attrib.get("content-desc", ""))
                        ).casefold()
                        is_undo_control = "undo" in control_label
                        if is_undo_control:
                            bounds = re.fullmatch(
                                r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                                node.attrib.get("bounds", ""),
                            )
                            if bounds:
                                left, top, right, bottom = map(int, bounds.groups())
                                undo_controls.append((top, left, right, bottom))
                        if undo and not is_undo_control:
                            continue
                        if not undo and (
                            "point" not in control_label
                            or is_undo_control
                            or "remove" in control_label
                        ):
                            continue
                        if node.attrib.get("enabled", "true").lower() != "true":
                            continue
                        bounds = re.fullmatch(
                            r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                            node.attrib.get("bounds", ""),
                        )
                        if bounds:
                            left, top, right, bottom = map(int, bounds.groups())
                            controls.append((top, left, right, bottom))
                    controls.sort(key=lambda bounds: bounds[0])
                    undo_controls.sort(key=lambda bounds: bounds[0])
                    if not undo and controls:
                        tallest_control = max(
                            bottom - top for top, _, _, bottom in controls
                        )
                        controls = [
                            control
                            for control in controls
                            if control[3] - control[0] >= tallest_control * 0.75
                        ]

                    set_markers = list(live_score_marker.finditer(label))
                    if len(set_markers) > 1:
                        player_index = (
                            side_index
                            if side_index is not None
                            else sum(
                                marker.start() < username_position
                                for marker in set_markers
                            )
                        )
                        scroll_toward_top = not undo and player_index == 0
                        selected_control = None
                        if undo:
                            if (
                                len(controls) >= len(set_markers)
                                and player_index < len(controls)
                            ):
                                selected_control = controls[player_index]
                        elif (
                            len(undo_controls) >= len(set_markers)
                            and player_index < len(undo_controls)
                        ):
                            upper_bound = (
                                undo_controls[player_index - 1][0]
                                if player_index > 0
                                else None
                            )
                            lower_bound = undo_controls[player_index][0]
                            player_controls = [
                                control
                                for control in controls
                                if (upper_bound is None or control[0] > upper_bound)
                                and control[0] < lower_bound
                            ]
                            if len(player_controls) == 1:
                                selected_control = player_controls[0]
                        elif player_index < len(controls):
                            selected_control = controls[player_index]
                        if selected_control is not None:
                            top, left, right, bottom = selected_control
                            self.driver.execute_script(
                                "mobile: clickGesture",
                                {"x": (left + right) // 2, "y": (top + bottom) // 2},
                            )
                            return
                    elif len(player_order) > 1:
                        player_index = next(
                            (
                                index
                                for index, name in enumerate(player_order)
                                if name.casefold() == username.casefold()
                            ),
                            None,
                        )
                        scroll_toward_top = player_index in (None, 0)
                        if player_index is not None and player_index < len(controls):
                            top, left, right, bottom = controls[player_index]
                            self.driver.execute_script(
                                "mobile: clickGesture",
                                {"x": (left + right) // 2, "y": (top + bottom) // 2},
                            )
                            return
                    else:
                        player_y = player_bounds[1]
                        below_player = [
                            bounds for bounds in controls if bounds[0] >= player_y
                        ]
                        if below_player:
                            top, left, right, bottom = below_player[0]
                            self.driver.execute_script(
                                "mobile: clickGesture",
                                {"x": (left + right) // 2, "y": (top + bottom) // 2},
                            )
                            return
            except StaleElementReferenceException:
                continue

            if attempt < 5:
                scroll_view = next(
                    (
                        node
                        for node in root.iter()
                        if node.attrib.get("class") == "android.widget.ScrollView"
                        and node.attrib.get("displayed", "true").lower() == "true"
                    ),
                    None,
                )
                bounds = (
                    re.fullmatch(
                        r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                        scroll_view.attrib.get("bounds", ""),
                    )
                    if scroll_view is not None
                    else None
                )
                if bounds:
                    _, scroll_top, _, scroll_bottom = map(int, bounds.groups())
                    scroll_top = max(0, scroll_top)
                    scroll_bottom = min(window["height"], scroll_bottom)
                else:
                    scroll_top = int(window["height"] * 0.35)
                    scroll_bottom = int(window["height"] * 0.90)

                scroll_height = scroll_bottom - scroll_top
                start_y = scroll_top + int(scroll_height * 0.30)
                end_y = scroll_top + int(scroll_height * 0.70)
                if not scroll_toward_top:
                    start_y, end_y = end_y, start_y
                self.driver.swipe(
                    window["width"] // 2,
                    start_y,
                    window["width"] // 2,
                    end_y,
                    450,
                )
        action = "Undo point" if undo else "Add Point"
        raise TimeoutException(f"{action} control for {username} was not visible.")

    def _click_point_and_wait_for_score_change(
        self,
        username: str,
        self_username: str,
        opponent_username: str,
        *,
        side_index: int,
        undo: bool = False,
    ) -> None:
        before = self._active_set_score_map_for_players(
            self.driver.page_source,
            self_username,
            opponent_username,
        )
        self._click_point_for_player(username, side_index=side_index, undo=undo)
        if before is None:
            return

        key = username.casefold()
        timeout = getattr(self, "timeout", get_wait_timeout_seconds())

        def score_changed(driver):
            current = self._active_set_score_map_for_players(
                driver.page_source,
                self_username,
                opponent_username,
            )
            if current is None or set(current) != set(before):
                return False
            return (
                current[key] < before[key]
                if undo
                else current[key] > before[key]
            )

        action = "Undoing" if undo else "Scoring"
        WebDriverWait(self.driver, timeout).until(
            score_changed,
            f"{action} a point for {username} did not update the live score",
        )

    def _visible_clickable_labels(self) -> set[str]:
        """Return labels for all enabled clickable controls in the current view."""
        labels = set()
        controls = self.driver.find_elements(
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().clickable(true)',
        )
        for control in controls:
            if not control.is_displayed() or not control.is_enabled():
                continue
            label = self._element_label(control)
            if label:
                labels.add(" ".join(label.casefold().split()))
        return labels

    def inspect_pro_mode_and_return_quick(self) -> set[str]:
        """Audit all Pro score controls without activating scoring actions."""
        self._click_first_while_scrolling(self.PRO_MODE_LOCATORS, "Pro mode")
        try:
            return self._audit_pro_mode_controls()
        finally:
            self._click_first_while_scrolling(self.QUICK_MODE_LOCATORS, "Return to Quick mode")

    def _audit_pro_mode_controls(self) -> set[str]:
        controls: set[str] = set()
        visited_views: set[tuple[tuple[str, str], ...]] = set()
        for _ in range(20):
            controls.update(self._visible_clickable_labels())
            view = self._pro_mode_view_signature()
            if view in visited_views:
                break
            visited_views.add(view)
            if not self._scroll_pro_mode_score_view():
                break
            if self._pro_mode_view_signature() == view:
                break

        expected_controls = (
            "quick",
            "pro",
            "pause",
            "end set",
            "ace point",
            "serve in rally goes on",
        )
        missing = [label for label in expected_controls if label not in controls]
        if not any(
            label in controls
            for label in (
                "service fault point to them",
                "serve error point to them",
            )
        ):
            missing.append("service fault/serve error point to them")
        if missing:
            raise AssertionError(
                "Pro mode is missing expected clickable controls: "
                + ", ".join(missing)
            )
        return controls

    def _pro_mode_view_signature(self) -> tuple[tuple[str, str], ...]:
        try:
            root = ElementTree.fromstring(self.driver.page_source)
        except ElementTree.ParseError as error:
            raise AssertionError("Could not parse the Pro score view") from error

        scroll_view = next(
            (
                node
                for node in reversed(list(root.iter()))
                if node.attrib.get("scrollable", "").casefold() == "true"
                and node.attrib.get("displayed", "true").casefold() == "true"
            ),
            None,
        )
        if scroll_view is None:
            return tuple(sorted((label, "") for label in self._visible_clickable_labels()))

        signature = []
        for node in scroll_view.iter():
            if (
                node.attrib.get("clickable", "").casefold() != "true"
                or node.attrib.get("displayed", "true").casefold() != "true"
            ):
                continue
            label = " ".join(
                (node.attrib.get("text", ""), node.attrib.get("content-desc", ""))
            ).strip()
            bounds = node.attrib.get("bounds", "")
            if label and bounds:
                signature.append((label.casefold(), bounds))
        return tuple(sorted(signature))

    def _scroll_pro_mode_score_view(self) -> bool:
        scrollables = self.driver.find_elements(
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().scrollable(true)',
        )
        scrollable = next(
            (
                element
                for element in reversed(scrollables)
                if element.is_displayed()
            ),
            None,
        )
        if scrollable is None:
            return False

        bounds = scrollable.rect
        top = bounds["y"]
        bottom = top + bounds["height"]
        if bottom <= top:
            return False
        x = bounds["x"] + bounds["width"] // 2
        self.driver.swipe(
            x,
            top + int((bottom - top) * 0.8),
            x,
            top + int((bottom - top) * 0.3),
            400,
        )
        return True

    def _score_ace_points_in_pro_mode(
        self,
        self_username: str,
        opponent_username: str,
    ) -> set[str] | None:
        """Score both sides to their Pro target, then return to Quick."""
        side_scores = self._active_set_scores(self.driver.page_source)
        if side_scores is None:
            raise AssertionError("Could not read the active set scores before Pro scoring")
        expected_scores = self._scores_by_side_order(side_scores)
        original_scores = dict(expected_scores)
        target_scores = {
            0: self.PRO_MODE_POINTS_PER_SIDE,
            1: self.PRO_MODE_POINTS_PER_SIDE,
        }
        if expected_scores == target_scores:
            return set()
        if any(
            score not in range(self.PRO_MODE_POINTS_PER_SIDE)
            for score in expected_scores.values()
        ):
            raise AssertionError(
                "Pro setup score must be below the configured per-side target "
                f"of {self.PRO_MODE_POINTS_PER_SIDE}; got {expected_scores}"
            )

        try:
            self._click_first_while_scrolling(self.PRO_MODE_LOCATORS, "Pro mode")
        except TimeoutException:
            LOGGER.info("Pro mode is unavailable; continuing with Quick scoring")
            return None
        succeeded = False
        try:
            try:
                self.wait.until(
                    lambda _driver: any(
                        self._visible(locator) for locator in self.ACE_POINT_LOCATORS
                    ),
                    "Pro Ace Point control did not appear",
                )
            except TimeoutException:
                if not any(
                    self._visible(locator) for locator in self.QUICK_MODE_LOCATORS
                ):
                    raise
                self._click_first_while_scrolling(
                    self.QUICK_MODE_LOCATORS,
                    "Return to Quick mode when Pro scoring is unavailable",
                )
                LOGGER.info(
                    "Pro scoring controls are unavailable; continuing with Quick scoring"
                )
                succeeded = True
                return None

            def award_pro_point(
                locators,
                label: str,
                side_index: int | None,
                verification_message: str,
            ) -> int:
                before_scores = dict(expected_scores)
                point_target_scores = dict(before_scores)
                if side_index is not None:
                    point_target_scores[side_index] += 1

                def registered_point(_driver):
                    current_scores = self._pro_mode_active_set_score_map(
                        self.driver.page_source,
                        self_username,
                        opponent_username,
                    )
                    if current_scores is None:
                        return False
                    if side_index is None:
                        awarded_sides = [
                            candidate
                            for candidate in (0, 1)
                            if current_scores[candidate] == before_scores[candidate] + 1
                            and current_scores[1 - candidate] == before_scores[1 - candidate]
                        ]
                        if len(awarded_sides) == 1:
                            return current_scores, awarded_sides[0]
                    elif current_scores == point_target_scores:
                        return current_scores, side_index

                    if current_scores != before_scores:
                        raise AssertionError(
                            f"Unexpected Pro score after {label}: {current_scores}; "
                            f"expected one point for "
                            f"{'either side' if side_index is None else side_index}"
                        )
                    return False

                try:
                    self._click_first_while_scrolling(locators, label)
                except StaleElementReferenceException:
                    result = self.wait.until(
                        registered_point,
                        "Could not read the Pro score after a stale point control",
                    )
                    if result:
                        observed_scores, awarded_side = result
                        expected_scores.update(observed_scores)
                        return awarded_side
                    self._click_first_while_scrolling(locators, label)

                observed_scores, awarded_side = self.wait.until(
                    registered_point,
                    verification_message,
                )
                expected_scores.update(observed_scores)
                return awarded_side

            serving_side = award_pro_point(
                self.ACE_POINT_LOCATORS,
                "Ace Point for the active side",
                None,
                "Ace Point did not register for the active side",
            )
            while expected_scores != target_scores:
                if self.PRO_SERVICE_FAULT_IS_SIDE_OUT:
                    other_side = 1 - serving_side
                    if expected_scores[other_side] < target_scores[other_side]:
                        before_scores = dict(expected_scores)

                        def registered_side_out(_driver):
                            current_scores = self._pro_mode_active_set_score_map(
                                self.driver.page_source,
                                self_username,
                                opponent_username,
                            )
                            if current_scores is None:
                                return False
                            if current_scores != before_scores:
                                raise AssertionError(
                                    "Unexpected Pro score after service fault side out: "
                                    f"{current_scores}; expected {before_scores}"
                                )
                            next_serving_side = self._pro_mode_side_out_serving_side(
                                self.driver.page_source,
                                self_username,
                                opponent_username,
                            )
                            if next_serving_side == other_side:
                                return current_scores, next_serving_side
                            return False

                        self._click_first_while_scrolling(
                            self.SERVICE_FAULT_POINT_TO_THEM_LOCATORS,
                            "Service fault side out to switch serving sides",
                        )
                        observed_scores, serving_side = self.wait.until(
                            registered_side_out,
                            "Pickleball service fault did not switch serving sides",
                        )
                        expected_scores.update(observed_scores)

                    if expected_scores[serving_side] < target_scores[serving_side]:
                        serving_side = award_pro_point(
                            self.ACE_POINT_LOCATORS,
                            f"Ace Point for serving side {serving_side}",
                            serving_side,
                            "Ace Point did not register for the serving side",
                        )
                    continue

                other_side = 1 - serving_side
                if expected_scores[other_side] < target_scores[other_side]:
                    serving_side = award_pro_point(
                        self.SERVICE_FAULT_POINT_TO_THEM_LOCATORS,
                        f"Service fault point to them for side {other_side}",
                        other_side,
                        "Service fault did not register for the other side",
                    )
                if expected_scores == target_scores:
                    break
                if expected_scores[serving_side] < target_scores[serving_side]:
                    serving_side = award_pro_point(
                        self.ACE_POINT_LOCATORS,
                        f"Ace Point for side {serving_side}",
                        serving_side,
                        "Ace Point did not register for the serving side",
                    )

            controls = self._audit_pro_mode_controls()
            self._click_first_while_scrolling(
                self.QUICK_MODE_LOCATORS,
                "Quick mode to verify Pro Ace Points",
            )
            observed_scores = self.wait.until(
                lambda _driver: (
                    current
                    if (
                        score_state := self._active_set_scores(
                            self.driver.page_source
                        )
                    )
                    and (
                        current := self._scores_by_side_order(score_state)
                    )
                    else False
                ),
                "Quick mode did not show the scores after Pro scoring",
            )
            if observed_scores != target_scores:
                raise AssertionError(
                    f"Pro scoring changed the score to {observed_scores}; "
                    f"expected {target_scores} from {original_scores}."
                )
            succeeded = True
            return controls
        finally:
            if not succeeded:
                self._click_first_while_scrolling(
                    self.QUICK_MODE_LOCATORS,
                    "Return to Quick mode after Pro scoring failure",
                )

    def _score_set_two_pro_points(
        self,
        self_username: str,
        opponent_username: str,
    ) -> bool:
        """Score the shared Pro setup, returning whether Pro mode was available."""
        return (
            self._score_ace_points_in_pro_mode(
                self_username,
                opponent_username,
            )
            is not None
        )

    def _match_settings_options(self) -> tuple[str, ...]:
        options: list[str] = []
        seen: set[str] = set()
        for _ in range(10):
            try:
                root = ElementTree.fromstring(self.driver.page_source)
            except ElementTree.ParseError as error:
                raise AssertionError("Could not parse the match settings UI") from error
            for node in root.iter():
                if node.attrib.get("displayed") != "true":
                    continue
                label = (
                    node.attrib.get("content-desc", "")
                    or node.attrib.get("text", "")
                ).strip()
                if label and label.casefold() != "scrim" and label not in seen:
                    seen.add(label)
                    options.append(label)

            scrollables = self.driver.find_elements(
                AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().scrollable(true)',
            )
            scrollable = next(
                (
                    element
                    for element in reversed(scrollables)
                    if element.is_displayed()
                ),
                None,
            )
            if scrollable is None:
                break
            rect = scrollable.rect
            before = self.driver.page_source
            self.driver.swipe(
                rect["x"] + rect["width"] // 2,
                rect["y"] + int(rect["height"] * 0.8),
                rect["x"] + rect["width"] // 2,
                rect["y"] + int(rect["height"] * 0.3),
                400,
            )
            if self.driver.page_source == before:
                break
        return tuple(options)

    def _open_match_tools(self) -> None:
        self._click(self.MATCH_SETTINGS_BUTTON)

    def _review_match_settings_after_first_set(self) -> None:
        """Inspect Match tools after set one and close it without changing settings."""
        if not any(
            self._visible(locator)
            for locator in self.CLOSE_MATCH_TOOLS_LOCATORS
        ):
            self._open_match_tools()
        self.wait.until(
            lambda _driver: any(
                self._visible(locator)
                for locator in (
                    *self.SETTINGS_CANCEL_LOCATORS,
                    *self.CLOSE_MATCH_TOOLS_LOCATORS,
                )
            ),
            "Match tools did not open",
        )
        if "match tools" not in self.driver.page_source.casefold():
            raise AssertionError("The Settings control did not open Match tools")

        settings_options = self._match_settings_options()
        if not settings_options:
            raise AssertionError("Match Settings did not expose any visible options")
        LOGGER.info(
            "Observed match settings options: %s",
            " | ".join(settings_options),
        )

        if any(self._visible(locator) for locator in self.SETTINGS_CANCEL_LOCATORS):
            self._click_first_while_scrolling(
                self.SETTINGS_CANCEL_LOCATORS,
                "Cancel Match Settings",
            )
            self.wait.until(
                lambda _driver: any(
                    self._visible(locator)
                    for locator in self.CLOSE_MATCH_TOOLS_LOCATORS
                )
                or "match tools" not in self.driver.page_source.casefold(),
                "Canceling Match Settings did not close the dialog or Match tools",
            )

        if any(
            self._visible(locator)
            for locator in self.CLOSE_MATCH_TOOLS_LOCATORS
        ):
            self._click_first(
                self.CLOSE_MATCH_TOOLS_LOCATORS,
                "Close match tools",
            )
            LOGGER.info("Opened, checked, and closed match settings")
        else:
            LOGGER.info("Canceling Match Settings also closed Match tools")
        self.wait.until(
            lambda _driver: "match tools" not in self.driver.page_source.casefold(),
            "Match tools did not close",
        )

    def _close_match_tools_if_open(self) -> None:
        """Close the Match tools drawer so the underlying match screen can be resumed."""
        if "match tools" not in self.driver.page_source.casefold():
            return
        if not any(
            self._visible(locator)
            for locator in self.CLOSE_MATCH_TOOLS_LOCATORS
        ):
            raise TimeoutException(
                "Match tools is open but its Close match tools control is unavailable"
            )
        self._click_first(
            self.CLOSE_MATCH_TOOLS_LOCATORS,
            "Close match tools before resuming",
        )
        self.wait.until(
            lambda _driver: "match tools" not in self.driver.page_source.casefold(),
            "Match tools did not close before resuming the match",
        )

    def _score_one_set(
        self,
        self_username: str,
        opponent_username: str,
        *,
        use_pro_ace_points: bool = False,
    ) -> None:
        self._start_unstarted_set_if_needed()
        source = self.driver.page_source
        if "paused" in source.casefold():
            if not any(self._visible(locator) for locator in self.RESUME_MATCH_LOCATORS):
                raise TimeoutException(
                    "The match is paused but the Resume control is unavailable"
                )
            self._click_first_while_scrolling(
                self.RESUME_MATCH_LOCATORS,
                "Resume paused match",
            )
            self.wait.until(
                lambda _driver: not any(
                    self._visible(locator) for locator in self.RESUME_MATCH_LOCATORS
                ),
                "Paused match did not resume",
            )
            source = self.driver.page_source
        existing_scores = self._active_set_score_map(source)
        if (
            use_pro_ace_points
            and not self._end_set_confirmation_is_open()
            and self._unfinished_set_scores(source) is None
        ):
            ordered_scores = self._active_set_score_map_for_players(
                source,
                self_username,
                opponent_username,
            )
            if (
                ordered_scores is not None
                and any(ordered_scores.values())
                and all(score in (0, 1) for score in ordered_scores.values())
                and 0 in ordered_scores.values()
                and all(
                    score < self.PRO_MODE_POINTS_PER_SIDE
                    for score in ordered_scores.values()
                )
            ):
                self._score_ace_points_in_pro_mode(
                    self_username,
                    opponent_username,
                )
                self._end_set(self_username, opponent_username)
                return
        if (
            self._end_set_confirmation_is_open()
            or self._unfinished_set_scores(source) is not None
            or (
                existing_scores is not None
                and any(existing_scores.values())
            )
        ):
            self._end_set(self_username, opponent_username)
            return
        pro_points_per_side = 0
        if use_pro_ace_points:
            pro_mode_available = self._score_set_two_pro_points(
                self_username,
                opponent_username,
            )
            if pro_mode_available:
                pro_points_per_side = self.PRO_MODE_POINTS_PER_SIDE
        for _ in range(3):
            self._click_point_and_wait_for_score_change(
                self_username,
                self_username,
                opponent_username,
                side_index=0,
            )
        opponent_quick_points = (
            self.PLAY_NOW_OPPONENT_SCORE - pro_points_per_side
        )
        for _ in range(opponent_quick_points):
            self._click_point_and_wait_for_score_change(
                opponent_username,
                self_username,
                opponent_username,
                side_index=1,
            )
        for _ in range(3):
            self._click_point_and_wait_for_score_change(
                self_username,
                self_username,
                opponent_username,
                side_index=0,
            )
        self._click_point_and_wait_for_score_change(
            self_username,
            self_username,
            opponent_username,
            side_index=0,
            undo=True,
        )
        for _ in range(
            self.PLAY_NOW_SET_SCORE - (3 + 3 - 1) - pro_points_per_side
        ):
            self._click_point_and_wait_for_score_change(
                self_username,
                self_username,
                opponent_username,
                side_index=0,
            )
        self._end_set(self_username, opponent_username)

    def _start_unstarted_set_if_needed(self) -> None:
        source = self.driver.page_source
        if "not started" not in source.casefold():
            return

        set_number = self._unstarted_set_number(source)
        if set_number == 1:
            locators, label = self.START_SET_ONE_LOCATORS, "Start set 1"
        elif set_number == 2:
            locators, label = self.START_SET_TWO_LOCATORS, "Start set 2"
        else:
            raise AssertionError(
                "Could not determine which unstarted set is currently selected"
            )
        self._click_first_while_scrolling(locators, label)

    def _select_set_two(self) -> None:
        """Select Set 2, activating the in-screen prompt when no tab is exposed."""
        source = self.driver.page_source
        try:
            root = ElementTree.fromstring(source)
        except ElementTree.ParseError:
            self._click_first_while_scrolling(self.SET_TWO_LOCATORS, "Set 2 tab")
            return

        for node in root.iter():
            label = " ".join(
                (
                    node.attrib.get("text", "")
                    + " "
                    + node.attrib.get("content-desc", "")
                ).split()
            )
            if (
                "start set 2 to begin scoring" not in label.casefold()
                or node.attrib.get("displayed", "true").casefold() != "true"
            ):
                continue
            bounds = re.fullmatch(
                r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                node.attrib.get("bounds", ""),
            )
            if not bounds:
                continue
            left, top, right, bottom = (int(value) for value in bounds.groups())
            self.driver.execute_script(
                "mobile: clickGesture",
                {"x": (left + right) // 2, "y": (top + bottom) // 2},
            )
            self.wait.until(
                lambda _driver: "start set 2 to begin scoring"
                not in self.driver.page_source.casefold(),
                "Set 2 did not open after selecting its start prompt",
            )
            return

        self._click_first_while_scrolling(self.SET_TWO_LOCATORS, "Set 2 tab")

    @staticmethod
    def _unstarted_set_number(source: str) -> int | None:
        try:
            root = ElementTree.fromstring(source)
            labels = (
                node.attrib.get("content-desc", "") or node.attrib.get("text", "")
                for node in root.iter()
            )
        except ElementTree.ParseError:
            labels = (source,)

        for label in labels:
            match = re.search(
                r"\bset\s+([12])\s+not\s+started\b",
                " ".join(label.casefold().split()),
            )
            if match:
                return int(match.group(1))
        return None

    def _set_dialog_scores_for_players(
        self,
        source: str,
        self_username: str,
        opponent_username: str,
    ):
        scores = self._set_dialog_scores(source)
        if scores is not None:
            return scores

        leading_scores = self._early_set_dialog_leading_scores(source)
        if leading_scores is None:
            return None
        leader, leader_score, other_score = leading_scores
        if self._score_player_names_match(leader, self_username):
            return self_username, leader_score, opponent_username, other_score
        if self._score_player_names_match(leader, opponent_username):
            return self_username, other_score, opponent_username, leader_score
        return None

    @staticmethod
    def _early_set_dialog_leading_scores(
        source: str,
    ) -> tuple[str, int, int] | None:
        try:
            root = ElementTree.fromstring(source)
            labels = (
                " ".join(
                    (node.attrib.get("text", ""), node.attrib.get("content-desc", ""))
                )
                for node in root.iter()
            )
        except ElementTree.ParseError:
            labels = (source,)

        early_set_score = re.compile(
            r"(?:no side has reached the set target yet\.?\s*)?"
            r"(?P<leader>.+?)\s+leads\s+"
            r"(?P<leader_score>\d+)\D+"
            r"(?P<other_score>\d+)\b.*?\bso\s+(?P=leader)\s+wins this set\b",
            flags=re.IGNORECASE,
        )
        for label in labels:
            match = early_set_score.search(" ".join(label.split()))
            if match:
                return (
                    match.group("leader").strip(),
                    int(match.group("leader_score")),
                    int(match.group("other_score")),
                )
        return None

    def _end_set(self, self_username: str, opponent_username: str) -> None:
        timeout = getattr(self, "timeout", get_wait_timeout_seconds())
        expected_scores = {
            self_username.casefold(): self.PLAY_NOW_SET_SCORE,
            opponent_username.casefold(): self.PLAY_NOW_OPPONENT_SCORE,
        }

        def active_scores_for_players(source: str):
            return self._active_set_score_map_for_players(
                source,
                self_username,
                opponent_username,
            )

        def scores_for_players_from_source(source: str):
            scores = active_scores_for_players(source)
            if scores is not None:
                return scores
            dialog_scores = self._set_dialog_scores_for_players(
                source,
                self_username,
                opponent_username,
            )
            if dialog_scores is None:
                return None
            return self._score_map_for_players(
                *dialog_scores,
                self_username,
                opponent_username,
            )

        source = self.driver.page_source
        confirmation_open = self._end_set_confirmation_is_open()
        if confirmation_open:
            dialog_scores = self._set_dialog_scores_for_players(
                source,
                self_username,
                opponent_username,
            )
            if dialog_scores is None:
                if self._early_set_dialog_leading_scores(source) is not None:
                    raise AssertionError(
                        "Cannot map the early set dialog leader to the top or bottom side"
                    )
                raise AssertionError(
                    "Cannot verify the set-end confirmation score; refusing to confirm"
                )
            scores = self._score_map_for_players(
                *dialog_scores,
                self_username,
                opponent_username,
            )
            if scores is None:
                raise AssertionError(
                    "Cannot map the set-end confirmation to both match players"
                )
            if scores != expected_scores:
                self._click_first(
                    self.CANCEL_END_SET_LOCATORS,
                    "Cancel confirmation before target score",
                )
                WebDriverWait(self.driver, timeout).until(
                    lambda driver: not self._set_end_confirmation_in(
                        driver.page_source
                    )
                )
                confirmation_open = False
                scores = WebDriverWait(self.driver, timeout).until(
                    lambda driver: active_scores_for_players(driver.page_source)
                )
        else:
            unfinished_scores = self._unfinished_set_scores(source)
            if unfinished_scores is not None:
                scores = self._score_map_for_players(
                    *unfinished_scores,
                    self_username,
                    opponent_username,
                )
                if scores is None:
                    raise TimeoutException(
                        "Could not map unfinished set scores to both match players"
                    )
                self._click_first(
                    self.KEEP_PLAYING_LOCATORS,
                    "Keep playing before target score",
                )
                scores = WebDriverWait(self.driver, timeout).until(
                    lambda driver: active_scores_for_players(driver.page_source)
                )
            else:
                scores = active_scores_for_players(source)
                if scores is None:
                    if self._active_set_score_map(source) is None:
                        raise TimeoutException(
                            "Cannot verify live set score; refusing to click End set"
                        )

        if scores is None or set(scores) != set(expected_scores):
            def matching_player_scores(driver):
                current = active_scores_for_players(driver.page_source)
                if current is not None and set(current) == set(expected_scores):
                    return current
                return False

            scores = WebDriverWait(self.driver, timeout).until(
                matching_player_scores,
                "The active score did not show both requested match players",
            )
        for side_index, username in (
            (1, opponent_username),
            (0, self_username),
        ):
            key = username.casefold()
            while scores[key] > expected_scores[key]:
                previous = dict(scores)
                self._click_point_for_player(
                    username,
                    side_index=side_index,
                    undo=True,
                )
                updated = WebDriverWait(self.driver, timeout).until(
                    lambda driver: (
                        current
                        if (
                            current := active_scores_for_players(driver.page_source)
                        )
                        and current[key] < previous[key]
                        else False
                    ),
                    f"Undoing a point for {username} did not update the live score",
                )
                scores = updated
            while scores[key] < expected_scores[key]:
                previous = dict(scores)
                self._click_point_for_player(
                    username,
                    side_index=side_index,
                )
                updated = WebDriverWait(self.driver, timeout).until(
                    lambda driver: (
                        current
                        if (
                            current := scores_for_players_from_source(
                                driver.page_source
                            )
                        )
                        and current[key] > previous[key]
                        else False
                    ),
                    f"Scoring a point for {username} did not update the live score",
                )
                scores = updated

        if not confirmation_open and not self._end_set_confirmation_is_open():
            WebDriverWait(self.driver, timeout).until(
                lambda driver: active_scores_for_players(driver.page_source)
                == expected_scores,
                "Refusing to click End set before the target score is reached",
            )
            self._click_first_while_scrolling(
                self.END_SET_LOCATORS,
                "End set control at target score",
            )

        def exact_confirmation_open(driver):
            current = driver.page_source
            if not self._end_set_confirmation_is_open():
                return False
            early_scores = self._early_set_dialog_leading_scores(current)
            if early_scores is not None and not confirmation_open:
                return sorted(early_scores[1:]) == sorted(expected_scores.values())
            confirmed_scores = self._set_dialog_scores_for_players(
                current,
                self_username,
                opponent_username,
            )
            if confirmed_scores is None:
                return False
            confirmed_score_map = self._score_map_for_players(
                *confirmed_scores,
                self_username,
                opponent_username,
            )
            return confirmed_score_map == expected_scores

        WebDriverWait(self.driver, timeout).until(exact_confirmation_open)
        for attempt in range(self.END_SET_CONFIRMATION_ATTEMPTS):
            self._click_first(self.CONFIRM_END_SET_LOCATORS, "Confirm End set")
            try:
                WebDriverWait(
                    self.driver,
                    timeout,
                ).until(
                    lambda driver: not self._set_end_confirmation_in(
                        driver.page_source
                    )
                )
                return
            except TimeoutException as exc:
                if not self._end_set_confirmation_is_open():
                    return
                if attempt == self.END_SET_CONFIRMATION_ATTEMPTS - 1:
                    raise TimeoutException(
                        "End set confirmation remained open after "
                        f"{self.END_SET_CONFIRMATION_ATTEMPTS} attempts"
                    ) from exc

    def _set_end_dialog_is_open(self, source: str) -> bool:
        return self._set_end_confirmation_in(source) or bool(
            self._unfinished_set_scores(source)
        )

    @staticmethod
    def _set_dialog_scores(source: str):
        try:
            root = ElementTree.fromstring(source)
            source = "\n".join(
                value
                for node in root.iter()
                for value in (node.attrib.get("text", ""), node.attrib.get("content-desc", ""))
                if value
            )
        except ElementTree.ParseError:
            pass
        match = re.search(
            r"(?:score now:|end set \d+\?)\s*(.+?)\s+(\d+)\D+(\d+)\s+(.+?)"
            r"(?=\s+Scores for this set\b|\r?\n|$)",
            source,
            flags=re.IGNORECASE,
        )
        if not match:
            return None
        first_player, first_score, second_score, second_player = match.groups()
        first_player = first_player.strip()
        second_player = second_player.strip().rstrip(".")
        if not first_player or not second_player:
            return None
        return first_player, int(first_score), second_player, int(second_score)

    @staticmethod
    def _active_set_scores(source: str):
        try:
            root = ElementTree.fromstring(source)
            labels = (
                " ".join(
                    (node.attrib.get("text", ""), node.attrib.get("content-desc", ""))
                )
                for node in root.iter()
            )
        except ElementTree.ParseError:
            labels = (source,)

        score_marker = re.compile(r"\b(\d+)\s+sets?\s+(\d+)\b", re.IGNORECASE)
        for label in labels:
            normalized = " ".join(label.split())
            markers = list(score_marker.finditer(normalized))
            if len(markers) != 2:
                continue

            first_player = normalized[: markers[0].start()].strip()
            second_player = normalized[markers[0].end() : markers[1].start()].strip()
            if first_player and second_player:
                return (
                    first_player,
                    int(markers[0].group(2)),
                    second_player,
                    int(markers[1].group(2)),
                )
        return None

    @classmethod
    def _active_set_score_map(cls, source: str) -> dict[str, int] | None:
        score_state = cls._active_set_scores(source)
        if score_state is None:
            return None
        first_player, first_score, second_player, second_score = score_state
        return {
            first_player.casefold(): first_score,
            second_player.casefold(): second_score,
        }

    @staticmethod
    def _score_player_names_match(displayed_name: str, requested_name: str) -> bool:
        def without_avatar_initial(name: str) -> str:
            parts = " ".join(name.split()).split()
            if (
                len(parts) > 1
                and len(parts[0]) == 1
                and parts[0].casefold() == parts[1][0].casefold()
            ):
                parts = parts[1:]
            return " ".join(parts).casefold()

        return without_avatar_initial(displayed_name) == without_avatar_initial(
            requested_name
        )

    @staticmethod
    def _score_map_for_players(
        first_player: str,
        first_score: int,
        second_player: str,
        second_score: int,
        self_username: str,
        opponent_username: str,
    ) -> dict[str, int] | None:
        if not first_player.strip() or not second_player.strip():
            return None
        return {
            self_username.casefold(): first_score,
            opponent_username.casefold(): second_score,
        }

    @classmethod
    def _active_set_score_map_for_players(
        cls,
        source: str,
        self_username: str,
        opponent_username: str,
    ) -> dict[str, int] | None:
        score_state = cls._active_set_scores(source)
        if score_state is None:
            return None
        return cls._score_map_for_players(
            *score_state,
            self_username,
            opponent_username,
        )

    @staticmethod
    def _scores_by_side_order(
        score_state: tuple[str, int, str, int],
    ) -> dict[int, int]:
        return {0: score_state[1], 1: score_state[3]}

    @classmethod
    def _pro_mode_active_set_score_map(
        cls,
        source: str,
        self_username: str,
        opponent_username: str,
    ) -> dict[int, int] | None:
        try:
            root = ElementTree.fromstring(source)
            labels = [
                " ".join(
                    (node.attrib.get("text", ""), node.attrib.get("content-desc", ""))
                )
                for node in root.iter()
                if node.attrib.get("displayed", "true").lower() == "true"
            ]
        except ElementTree.ParseError:
            labels = [source]

        score_pattern = re.compile(
            r"\brally\s+log\b.*?\b(\d+)\s*[-\u2013\u2014\ufffd]\s*(\d+)\b",
            re.IGNORECASE,
        )
        sides_pattern = re.compile(
            r"(?P<first>.+?)\bvs\b(?P<second>.+?)\brally\s+log\b",
            re.IGNORECASE,
        )
        normalized = " ".join(" ".join(labels).split())
        score = score_pattern.search(normalized)
        sides = sides_pattern.search(normalized)
        if (
            score is None
            or sides is None
            or not sides.group("first").strip()
            or not sides.group("second").strip()
        ):
            return None
        first_score, second_score = map(int, score.groups())
        return {
            0: first_score,
            1: second_score,
        }

    @classmethod
    def _pro_mode_serving_side(
        cls,
        source: str,
        first_side_name: str,
        second_side_name: str,
    ) -> int | None:
        try:
            root = ElementTree.fromstring(source)
            labels = [
                " ".join(
                    (node.attrib.get("text", ""), node.attrib.get("content-desc", ""))
                )
                for node in root.iter()
                if node.attrib.get("displayed", "true").lower() == "true"
            ]
        except ElementTree.ParseError:
            labels = (source,)

        serve_pattern = re.compile(
            r"(?P<name>[\w.-]+(?:\s+[\w.-]+)*)\s+serves?\b",
            re.IGNORECASE,
        )
        exact_matches = set()
        normalized_matches = set()
        rally_side_matches = set()
        side_names = (first_side_name, second_side_name)
        for label in labels:
            normalized_label = " ".join(label.split())
            serving_position = re.search(r"\bserves?\b", normalized_label, re.IGNORECASE)
            if serving_position is not None:
                markers = list(
                    re.finditer(
                        r"\b(US|THEM)\b",
                        normalized_label[: serving_position.start()],
                        re.IGNORECASE,
                    )
                )
                if markers:
                    rally_side_matches.add(
                        0 if markers[-1].group(1).casefold() == "us" else 1
                    )
                    continue
            match = serve_pattern.search(normalized_label)
            if match is None:
                continue
            serving_name = " ".join(match.group("name").split()).casefold()
            for side_index, side_name in enumerate(side_names):
                if serving_name == " ".join(side_name.split()).casefold():
                    exact_matches.add(side_index)
                elif cls._score_player_names_match(serving_name, side_name):
                    normalized_matches.add(side_index)
        if len(rally_side_matches) == 1:
            return next(iter(rally_side_matches))
        if rally_side_matches:
            return None
        if len(exact_matches) == 1:
            return next(iter(exact_matches))
        if exact_matches:
            return None
        if len(normalized_matches) == 1:
            return next(iter(normalized_matches))
        return None

    @classmethod
    def _pro_mode_side_out_serving_side(
        cls,
        source: str,
        first_side_name: str,
        second_side_name: str,
    ) -> int | None:
        try:
            root = ElementTree.fromstring(source)
            labels = [
                " ".join(
                    (node.attrib.get("text", ""), node.attrib.get("content-desc", ""))
                )
                for node in root.iter()
                if node.attrib.get("displayed", "true").lower() == "true"
            ]
        except ElementTree.ParseError:
            labels = [source]

        normalized = " ".join(" ".join(labels).split())
        match = re.search(
            r"\bside out\b.*?\b(?P<name>[\w.-]+(?:\s+[\w.-]+)*)\s+serves?\b",
            normalized,
            re.IGNORECASE,
        )
        if match is None:
            return None

        serving_name = " ".join(match.group("name").split()).casefold()
        side_names = (first_side_name, second_side_name)
        matches = [
            side_index
            for side_index, side_name in enumerate(side_names)
            if serving_name == " ".join(side_name.split()).casefold()
            or cls._score_player_names_match(serving_name, side_name)
        ]
        return matches[0] if len(matches) == 1 else None

    @classmethod
    def _has_two_match_sides(cls, source: str) -> bool:
        if cls._active_set_scores(source) is not None:
            return True
        player_names = {
            name.casefold()
            for name in re.findall(r"\buser[\w.-]+", source, flags=re.IGNORECASE)
        }
        return len(player_names) >= 2

    def _set_by_set_has_target_scores(self, text: str) -> bool:
        section = text.casefold().partition("set by set")[2]
        score_pairs = [
            (int(first), int(second))
            for first, second in re.findall(
                r"(?=(\b\d+)\s+(\d+\b))",
                section,
            )
        ]
        winning_score = (self.PLAY_NOW_SET_SCORE, self.PLAY_NOW_SET_SCORE)
        opponent_score = (
            self.PLAY_NOW_OPPONENT_SCORE,
            self.PLAY_NOW_OPPONENT_SCORE,
        )
        return any(
            score_pair == winning_score
            and any(
                later_pair == opponent_score
                for later_pair in score_pairs[index + 1 :]
            )
            for index, score_pair in enumerate(score_pairs)
        )

    @classmethod
    def _active_or_confirmation_score_map(cls, source: str) -> dict[str, int] | None:
        scores = cls._active_set_score_map(source)
        if scores is not None:
            return scores
        dialog_scores = cls._set_dialog_scores(source)
        if dialog_scores is None:
            return None
        first_player, first_score, second_player, second_score = dialog_scores
        return {
            first_player.casefold(): first_score,
            second_player.casefold(): second_score,
        }

    @staticmethod
    def _unfinished_set_scores(source: str):
        if "not finished" not in source.casefold() or "score now:" not in source.casefold():
            return None
        return BadmintonPlayNowScoring._set_dialog_scores(source)

    def _end_set_confirmation_is_open(self) -> bool:
        """Check that the irreversible end-set confirmation dialog is open."""
        return self._set_end_confirmation_in(self.driver.page_source)

    @staticmethod
    def _set_end_confirmation_in(source: str) -> bool:
        source = source.casefold()
        return "end set" in source and (
            "scores for this set can no longer be changed" in source
            or "scores for this set cannot be changed" in source
            or re.search(r"\bend set \d+ early\?", source) is not None
        )

    @staticmethod
    def _finish_match_confirmation_is_open(source: str) -> bool:
        normalized = source.casefold()
        has_finish_prompt = (
            "finish match?" in normalized
            or "finish match now?" in normalized
        )
        has_confirmation_message = (
            "the result will be saved" in normalized
            or "the remaining sets are not played" in normalized
        )
        return (
            has_finish_prompt
            and has_confirmation_message
        )

    def _confirm_finish_match_if_prompted(self) -> None:
        source = self.driver.page_source
        if not self._finish_match_confirmation_is_open(source):
            return

        try:
            root = ElementTree.fromstring(source)
            labels = [
                node.attrib.get("content-desc", "") or node.attrib.get("text", "")
                for node in root.iter()
            ]
        except ElementTree.ParseError:
            labels = [source]
        match = next(
            (
                result
                for label in labels
                if (
                    result := re.search(
                        r"^\s*(?:match decided\s+)?(.+?)\s+wins\s+2\D+0\b",
                        label,
                        flags=re.IGNORECASE,
                    )
                )
            ),
            None,
        )
        if not match:
            raise AssertionError(
                "Finish match confirmation did not show a verified 2-0 result"
            )
        confirmed_winner = match.group(1)
        if (
            self.winner_name
            and not self._score_player_names_match(
                self.winner_name, confirmed_winner
            )
        ):
            raise AssertionError(
                "Finish match confirmation winner does not match the selected scorer"
            )
        self.winner_name = confirmed_winner
        self._click_first_while_scrolling(
            self.CONFIRM_FINISH_MATCH_LOCATORS,
            "Confirm Finish match",
        )
        self.wait.until(
            lambda _driver: not self._finish_match_confirmation_is_open(
                self.driver.page_source
            )
        )

    @staticmethod
    def _set_end_confirmation_number(source: str) -> int | None:
        try:
            root = ElementTree.fromstring(source)
            labels = (
                node.attrib.get("content-desc", "") or node.attrib.get("text", "")
                for node in root.iter()
            )
        except ElementTree.ParseError:
            labels = (source,)

        for label in labels:
            match = re.search(
                r"\bend\s+set\s+([12])(?:\s+early)?\?",
                label,
                flags=re.IGNORECASE,
            )
            if match:
                return int(match.group(1))
        return None

    @staticmethod
    def _active_play_now_set_number(source: str) -> int | None:
        """Read the selected set from the match header, not from its tab list."""
        try:
            root = ElementTree.fromstring(source)
            labels = (
                node.attrib.get("content-desc", "") or node.attrib.get("text", "")
                for node in root.iter()
            )
        except ElementTree.ParseError:
            labels = (source,)

        for label in labels:
            if "badminton" not in label.casefold():
                continue
            match = re.search(r"\bset\s+([12])\b", label, flags=re.IGNORECASE)
            if match:
                return int(match.group(1))
        return None

    def _score_tab_is_visible(self, source: str) -> bool:
        if any(self._visible(locator) for locator in self.SCORE_TAB_LOCATORS):
            return True
        try:
            root = ElementTree.fromstring(source)
        except ElementTree.ParseError:
            return False
        for node in root.iter():
            if node.attrib.get("displayed", "true").casefold() == "false":
                continue
            label = node.attrib.get("content-desc", "") or node.attrib.get("text", "")
            if label.splitlines() and label.splitlines()[0].strip().casefold() == "score":
                return True
        return False

    def _is_active_set_two_score_screen(self, source: str | None = None) -> bool:
        """Recognize the live second-set screen using its visible Score tab."""
        source = self.driver.page_source if source is None else source
        return (
            self._active_play_now_set_number(source) == 2
            and self._score_tab_is_visible(source)
        )

    def _is_active_play_now_score_screen(self, source: str | None = None) -> bool:
        """Recognize an in-progress first or second set from the live scoreboard."""
        source = self.driver.page_source if source is None else source
        normalized = source.casefold()
        return (
            "badminton" in normalized
            and "live" in normalized
            and self._active_play_now_set_number(source) in {1, 2}
            and self._score_tab_is_visible(source)
        )

    def _is_unstarted_play_now_set_screen(self, source: str | None = None) -> bool:
        """Recognize a selected set that is ready to be started from Score."""
        source = self.driver.page_source if source is None else source
        return (
            "badminton" in source.casefold()
            and self._unstarted_set_number(source) in {1, 2}
            and self._score_tab_is_visible(source)
        )

    def _is_completed_match_result_screen(self, source: str | None = None) -> bool:
        """Recognize the completed-match page by its header and result tabs."""
        source = self.driver.page_source if source is None else source
        normalized = source.casefold()
        return "badminton" in normalized and "completed" in normalized and all(
            tab in normalized for tab in ("summary", "stats", "squads", "logs", "photos")
        )

    def _is_scoring_entry_screen_ready(self) -> bool:
        """Wait for Appium to restore a known home, toss, or scoring screen."""
        source = self.driver.page_source
        normalized = source.casefold()
        return (
            self._finish_match_confirmation_is_open(source)
            or
            (
                self._end_set_confirmation_is_open()
                and self._set_end_confirmation_number(source) in {1, 2}
            )
            or self._is_active_set_two_score_screen(source)
            or self._is_active_play_now_score_screen(source)
            or self._is_unstarted_play_now_set_screen(source)
            or any(self._visible(locator) for locator in self.PROFILE_ICON_LOCATORS)
            or "match toss" in normalized
            or "match confirmation" in normalized
            or "match id" in normalized
            or "start set 1" in normalized
        )

    def score_play_now_match(self, self_username: str, opponent_username: str) -> None:
        """Win both Play Now sets at the configured target scores."""
        self.winner_name = self_username
        self.player_names.update((self_username, opponent_username))
        source = self.driver.page_source
        active_set = self._active_play_now_set_number(source)
        if active_set is None:
            active_set = self._unstarted_set_number(source)
        if active_set == 2:
            self._score_one_set(
                self_username,
                opponent_username,
                use_pro_ace_points=True,
            )
        else:
            self._score_one_set(self_username, opponent_username)
            self._review_match_settings_after_first_set()
            self._select_set_two()
            self._score_one_set(
                self_username,
                opponent_username,
                use_pro_ace_points=True,
            )
        self._finish_match()

    def _finish_match(self) -> None:
        """Finish the match, confirm the verified winner, and validate Summary."""
        self._click_first_while_scrolling(
            self.FINISH_MATCH_LOCATORS,
            "Finish match control",
        )
        self._confirm_finish_match_if_prompted()
        self.verify_play_now_completed_match()

    def _play_now_match_is_complete(self) -> bool:
        """Recognize when the app has automatically completed the two-set match."""
        source = self.driver.page_source.casefold()
        return (
            ("finished" in source or "match decided" in source)
            and bool(re.search(r"\b2\s+sets\b", source))
            and bool(self.winner_name)
            and self.winner_name.casefold() in source
        )

    def verify_play_now_completed_match(self) -> None:
        """Verify Summary and audit every available result tab after the match."""
        self._click_first_while_scrolling(
            self.PLAY_NOW_SUMMARY_LOCATORS,
            "Play Now Summary tab",
        )
        summary = "\n".join(
            self.audit_visible_ui_to_end("Play Now Summary")
        ).lower()
        self._assert_contains_winner("Play Now Summary", summary)
        if (
            "set by set" in summary
            or "points per set" in summary
            or re.search(
                rf"\b{self.PLAY_NOW_SET_SCORE}\s*(?:[-:\u2013\u2014])\s*"
                rf"{self.PLAY_NOW_OPPONENT_SCORE}\b",
                summary,
            )
        ):
            self._assert_winning_score_is_shown("Play Now Summary", summary)
        else:
            assert "top scorer" in summary, (
                "Play Now Summary shows neither the expected set scores "
                "nor the match's top scorer"
            )

        if "timeline" in self.driver.page_source.casefold():
            self._click_first_while_scrolling(
                self.PLAY_NOW_TIMELINE_LOCATORS,
                "Play Now Timeline tab",
            )
            timeline = "\n".join(
                self.audit_visible_ui_to_end("Play Now Timeline")
            ).lower()
            assert "match completed successfully" in timeline, (
                "Play Now Timeline does not confirm successful match completion"
            )

        result_tabs = (
            (self.PLAY_NOW_STATS_LOCATORS, "Stats"),
            (self.PLAY_NOW_SQUADS_LOCATORS, "Squads"),
            (self.PLAY_NOW_LOGS_LOCATORS, "Logs"),
            (self.PLAY_NOW_PHOTOS_LOCATORS, "Photos"),
        )
        for locators, tab_name in result_tabs:
            self._click_tab_while_scrolling_horizontally(
                locators,
                f"{tab_name} tab",
            )
            tab_content = "\n".join(
                self.audit_visible_ui_to_end(tab_name)
            ).lower()
            if tab_name == "Squads":
                squad_players = set(
                    re.findall(r"\buser[\w.-]+", tab_content, flags=re.IGNORECASE)
                )
                roster_size = re.search(
                    r"\bplaying\b[^\d]{0,12}\d+\b",
                    tab_content,
                    flags=re.IGNORECASE,
                )
                assert squad_players or roster_size, (
                    "Squads does not show roster information"
                )
                if self.is_doubles:
                    assert len(squad_players) >= 4, (
                        "Doubles Squads does not show all four team players"
                    )
            elif tab_name == "Logs":
                self._assert_contains_winner("Logs", tab_content)
                assert "point" in tab_content or re.search(
                    r"\b[1-5]\b", tab_content
                ), "Logs contains no point records"
            elif tab_name == "Photos":
                assert (
                    "upload photos" in tab_content or "upload image" in tab_content
                ) or any(
                    element.is_displayed()
                    for locator in self.UPLOAD_PHOTOS_LOCATORS
                    for element in self.driver.find_elements(*locator)
                ), "Upload Photos is not available on the completed match"

    def score_winning_set(self) -> None:
        """Score the configured target, including the requested point removal."""
        self._click_times(self.ADD_SELF_POINT, 3)
        self._click(self.REMOVE_SELF_POINT)
        self._click_times(self.ADD_OPPONENT_POINT, self.PLAY_NOW_OPPONENT_SCORE)
        self._click_times(
            self.ADD_SELF_POINT,
            self.PLAY_NOW_SET_SCORE - 2,
        )
        self._click(self.RESET_SET)

    def _snapshot_text(self) -> str:
        """Return all visible text and accessibility labels in one snapshot."""
        try:
            root = ElementTree.fromstring(self.driver.page_source)
        except ElementTree.ParseError as exc:
            raise AssertionError("Could not read the current Android UI hierarchy") from exc

        parts = []
        for node in root.iter():
            if node.attrib.get("displayed", "true").lower() != "true":
                continue
            parts.extend((node.attrib.get("text", ""), node.attrib.get("content-desc", "")))
        return "\n".join(part for part in parts if part).lower()

    def _remember_match_people(self, source: str | None = None) -> None:
        """Capture the top and bottom match sides before the result replaces live UI."""
        source = source or self.driver.page_source
        score_state = self._active_set_scores(source)
        if score_state is not None:
            first_side, _, second_side, _ = score_state
            self.player_names.update((first_side, second_side))
            self.winner_name = first_side
            return

        try:
            root = ElementTree.fromstring(source)
            labels = (
                " ".join(
                    (
                        node.attrib.get("text", "")
                        + " "
                        + node.attrib.get("content-desc", "")
                    ).split()
                )
                for node in root.iter()
            )
        except ElementTree.ParseError:
            labels = (source,)

        for label in labels:
            sides = re.search(
                r"(.+?)\s+vs\.?\s+(.+?)\s+badminton\b",
                label,
                flags=re.IGNORECASE,
            )
            if not sides:
                continue
            first_side, second_side = (side.strip() for side in sides.groups())
            if not first_side or not second_side:
                continue
            self.player_names.update((first_side, second_side))
            self.winner_name = first_side
            self.is_doubles = self.is_doubles or "doubles" in source.casefold()
            return

        names = {
            match.group(0)
            for match in re.finditer(r"\buser[\w.-]+", source, flags=re.IGNORECASE)
        }
        self.player_names.update(names)

        # The selected scorer is the winning side in this deterministic flow.
        scorer = re.search(r"user[\w.-]+", source, flags=re.IGNORECASE)
        if scorer and self.winner_name is None:
            self.winner_name = scorer.group(0)

    def _visible_ui_signatures(self) -> set[str]:
        """Get a stable set of visible native controls for the selected result tab."""
        try:
            root = ElementTree.fromstring(self.driver.page_source)
        except ElementTree.ParseError as exc:
            raise AssertionError("Could not read the current Android UI hierarchy") from exc
        return {
            "|".join(node.attrib.get(key, "") for key in ("text", "content-desc", "class", "bounds"))
            for node in root.iter()
            if node.attrib.get("displayed", "true").lower() == "true"
        }

    def audit_visible_ui_to_end(self, tab_name: str, max_swipes: int = 10) -> set[str]:
        """Ensure a result tab has UI and inspect all of its scrollable content."""
        seen: set[str] = set()
        unchanged = 0
        window = self.driver.get_window_size()
        x = window["width"] // 2
        for _ in range(max_swipes):
            before = len(seen)
            seen.update(self._visible_ui_signatures())
            assert seen, f"No UI is visible in the {tab_name} tab"
            self.driver.swipe(x, int(window["height"] * .82), x, int(window["height"] * .30), 500)
            seen.update(self._visible_ui_signatures())
            unchanged = unchanged + 1 if len(seen) == before else 0
            if unchanged >= 2:
                break
        return seen

    def _assert_winning_score_is_shown(self, tab_name: str, text: str) -> None:
        """The scripted match must show two sets at the configured target scores."""
        text = text.casefold()
        scores = re.findall(
            rf"\b{self.PLAY_NOW_SET_SCORE}\s*(?:[-:\u2013\u2014])\s*"
            rf"{self.PLAY_NOW_OPPONENT_SCORE}\b",
            text,
        )
        points_per_set = re.search(
            rf"points per set.*?\bs1\b.*?\b{self.PLAY_NOW_SET_SCORE}\b"
            rf".*?\b{self.PLAY_NOW_OPPONENT_SCORE}\b"
            rf".*?\bs2\b.*?\b{self.PLAY_NOW_SET_SCORE}\b"
            rf".*?\b{self.PLAY_NOW_OPPONENT_SCORE}\b",
            text,
            flags=re.DOTALL,
        )
        set_by_set_scores = self._set_by_set_has_target_scores(text)
        assert len(scores) >= 2 or points_per_set or set_by_set_scores, (
            f"{tab_name} does not show both expected completed set scores "
            f"({self.PLAY_NOW_SET_SCORE}-{self.PLAY_NOW_OPPONENT_SCORE}); "
            f"found {len(scores)}"
        )

    def _assert_contains_winner(self, tab_name: str, text: str) -> None:
        assert self.winner_name, "The scorer name was not captured before scoring"
        assert self.winner_name.lower() in text, (
            f"{tab_name} does not show the declared winner {self.winner_name}"
        )

    def verify_completed_match_tabs(self) -> None:
        """Audit every result tab after the winner declaration.

        The scorer's side wins both scripted sets (7-3), so Summary and
        Scoreboard must show that winner and both set scores.  Logs must expose
        the scorer and point records.  Squad must contain the match players; a
        doubles match must expose at least four player names.  Photos exposes
        Upload Photos only to the scorer selected in this flow.
        """
        self._click(self.SUMMARY_TAB)
        summary = "\n".join(self.audit_visible_ui_to_end("Summary")).lower()
        assert "winner" in summary or "won" in summary, "Summary has no winner declaration"
        self._assert_contains_winner("Summary", summary)
        self._assert_winning_score_is_shown("Summary", summary)

        self._click(self.SCOREBOARD_TAB)
        scoreboard = "\n".join(self.audit_visible_ui_to_end("Scoreboard")).lower()
        self._assert_winning_score_is_shown("Scoreboard", scoreboard)

        self._click(self.LOGS_TAB)
        logs = "\n".join(self.audit_visible_ui_to_end("Logs")).lower()
        self._assert_contains_winner("Logs", logs)
        assert "point" in logs or re.search(r"\b[1-5]\b", logs), "Logs contains no point records"

        self._click(self.SQUAD_TAB)
        squad = "\n".join(self.audit_visible_ui_to_end("Squad")).lower()
        expected_people = self.player_names or {self.winner_name}
        shown_people = {name for name in expected_people if name and name.lower() in squad}
        assert shown_people, "Squad does not show any captured match player names"
        if self.is_doubles:
            squad_players = set(re.findall(r"\buser[\w.-]+", squad, flags=re.IGNORECASE))
            assert len(squad_players) >= 4, "Doubles Squad does not show all four team players"

        self._click(self.PHOTOS_TAB)
        photos = "\n".join(self.audit_visible_ui_to_end("Photos")).lower()
        assert "upload photos" in photos or any(
            element.is_displayed()
            for locator in self.UPLOAD_PHOTOS_LOCATORS
            for element in self.driver.find_elements(*locator)
        ), "Upload Photos is not available to the selected scorer"

    def _resume_early_set_confirmation(
        self,
        set_number: int,
        leader: str,
        leader_score: int,
        other_score: int,
    ) -> None:
        expected_scores = (
            self.PLAY_NOW_SET_SCORE,
            self.PLAY_NOW_OPPONENT_SCORE,
        )
        if (leader_score, other_score) != expected_scores:
            raise AssertionError(
                "Open early set confirmation does not show the expected "
                f"{expected_scores[0]}-{expected_scores[1]} score"
            )

        self._click_first(self.CONFIRM_END_SET_LOCATORS, "Confirm End set")
        timeout = getattr(self, "timeout", get_wait_timeout_seconds())
        WebDriverWait(self.driver, timeout).until(
            lambda driver: not self._set_end_confirmation_in(driver.page_source),
            "Early set confirmation did not close",
        )

        def live_match_sides(driver):
            scores = self._active_set_scores(driver.page_source)
            return (scores[0], scores[2]) if scores is not None else False

        first_side, second_side = WebDriverWait(self.driver, timeout).until(
            live_match_sides,
            "Could not read both dynamic match sides after confirming the set",
        )
        if self._score_player_names_match(leader, first_side):
            self_username, opponent_username = first_side, second_side
        elif self._score_player_names_match(leader, second_side):
            self_username, opponent_username = second_side, first_side
        else:
            raise AssertionError(
                "The early set winner does not match either live match side"
            )

        self.winner_name = self_username
        self.player_names.update((self_username, opponent_username))
        if set_number == 1:
            if self._active_play_now_set_number(self.driver.page_source) != 2:
                self._select_set_two()
            self._score_one_set(
                self_username,
                opponent_username,
                use_pro_ace_points=True,
            )
        self._finish_match()

    def complete_match_scoring_flow(self) -> None:
        """Run the requested two-set scoring flow and finish the match."""
        source_text = self.driver.page_source
        if self._is_completed_match_result_screen(source_text):
            self._remember_match_people(source_text)
            self.verify_play_now_completed_match()
            return

        self._close_match_tools_if_open()
        if not self._is_scoring_entry_screen_ready():
            self.wait.until(
                lambda _driver: self._is_scoring_entry_screen_ready(),
                "The app did not restore a recognizable scoring entry screen",
            )

        source_text = self.driver.page_source
        source = source_text.casefold()
        if self._finish_match_confirmation_is_open(source_text):
            self._confirm_finish_match_if_prompted()
            self.verify_play_now_completed_match()
            return
        confirmation_set_number = self._set_end_confirmation_number(source_text)
        resuming_set_confirmation = (
            self._end_set_confirmation_is_open()
            and confirmation_set_number in {1, 2}
        )
        already_scoring = (
            "badminton" in source
            and (
                resuming_set_confirmation
                or "match id" in source
                or "start set 1" in source
                or self._is_active_set_two_score_screen(source)
                or self._is_active_play_now_score_screen(source)
                or self._is_unstarted_play_now_set_screen(source)
            )
        )
        if not already_scoring and not resuming_set_confirmation:
            self.open_first_scheduled_match()
            self.confirm_scorer()
            self.complete_toss()

        if resuming_set_confirmation:
            early_scores = self._early_set_dialog_leading_scores(source_text)
            if early_scores is not None:
                self._resume_early_set_confirmation(
                    confirmation_set_number,
                    *early_scores,
                )
                return

            dialog_scores = self._set_dialog_scores(source_text)
            if dialog_scores is None:
                raise AssertionError(
                    "Cannot identify players and scores in the open set confirmation"
                )
            first_player, first_score, second_player, second_score = dialog_scores
            if first_score == self.PLAY_NOW_SET_SCORE:
                self_username, opponent_username = first_player, second_player
            elif second_score == self.PLAY_NOW_SET_SCORE:
                self_username, opponent_username = second_player, first_player
            else:
                raise AssertionError(
                    "Open Set 2 confirmation does not show the expected winning score"
                )
            self.winner_name = self_username
            self.player_names.update((self_username, opponent_username))
            self._end_set(self_username, opponent_username)
            if confirmation_set_number == 1:
                if self._active_play_now_set_number(self.driver.page_source) != 2:
                    self._select_set_two()
                self._score_one_set(
                    self_username,
                    opponent_username,
                    use_pro_ace_points=True,
                )
            self._finish_match()
            return

        source = self.driver.page_source.casefold()
        modern_score_ui = "badminton" in source and any(
            self._visible(locator) for locator in self.SCORE_TAB_LOCATORS
        )
        if not self.verify_info_ui_and_match_data():
            raise AssertionError("Score Info tab UI or match data is missing")
        self.open_live_scoring()
        if modern_score_ui:
            self._remember_match_people()
            self_username = self.winner_name
            opponent_username = next(
                (
                    name
                    for name in self.player_names
                    if name.casefold() != (self_username or "").casefold()
                ),
                None,
            )
            if not self_username or not opponent_username:
                raise AssertionError(
                    "Could not identify both match players for the scoring flow"
                )
            self.score_play_now_match(self_username, opponent_username)
            return
        self.score_winning_set()
        self.score_winning_set()
        self._click(self.FINISH_MATCH)
        self.verify_completed_match_tabs()


SetMatchScoring = BadmintonPlayNowScoring
