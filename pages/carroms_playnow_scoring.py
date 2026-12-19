"""Page object for creating and scoring a Carroms Play Now match."""

from __future__ import annotations

import logging
import re
import traceback
from pathlib import Path
from xml.etree import ElementTree

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.support.ui import WebDriverWait

from drivers.driver_manager import get_driver
from pages.badminton_playnow_scoring import BadmintonPlayNowScoring
from pages.carroms_playnow_singles_match_creation import (
    CarromsMatchCreation as ExistingCarromsMatchCreation,
)
from pages.logout_page import LogoutPage
from utils.configuration import AppiumConfig, get_short_wait_timeout_seconds
from utils.safety import require_destructive_opt_in


LOGGER = logging.getLogger(__name__)


class CarromsMatchCreation(ExistingCarromsMatchCreation):
    """Create Carroms matches using the shared scroll-aware sport selection."""


class CarromsPlayNowScoring(BadmintonPlayNowScoring):
    """Start, score, and verify a Carroms Play Now match."""

    PLAY_NOW_SET_SCORE = 7
    PLAY_NOW_OPPONENT_SCORE = 3
    PRO_MODE_POINTS_PER_SET = 2
    PROFILE_ICON_LOCATORS = (
        (AppiumBy.ACCESSIBILITY_ID, "Profile"),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Profile")'),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().descriptionContains("Profile")',
        ),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Profile")'),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().textContains("Profile")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().className("android.view.View").descriptionMatches("(?i)^[A-Z]$").clickable(true)',
        ),
    )
    MY_MATCHES_LOCATORS = (
        (AppiumBy.ACCESSIBILITY_ID, "My Matches"),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("My Matches")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("My Matches")'),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().descriptionStartsWith("My Matches")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().textStartsWith("My Matches")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().descriptionContains("My Matches")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().textContains("My Matches")',
        ),
    )
    START_SET_THREE_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Start set 3")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Start set 3")'),
    )
    SET_THREE_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Set 3")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Set 3")'),
    )
    CARROMS_RESUME_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Resume")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Resume")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Continue scoring")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Continue scoring")'),
    )
    SQUADS_TAB_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Squads")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("Squads")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Squads")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("Squads")'),
    )
    LOGS_TAB_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Logs")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("Logs")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Logs")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("Logs")'),
    )
    PHOTOS_TAB_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Photos")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("Photos")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Photos")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("Photos")'),
    )

    @staticmethod
    def _labels(source: str):
        try:
            root = ElementTree.fromstring(source)
            return (
                node.attrib.get("content-desc", "") or node.attrib.get("text", "")
                for node in root.iter()
            )
        except ElementTree.ParseError as exc:
            raise AssertionError("Could not read the Carroms UI hierarchy") from exc

    @staticmethod
    def _is_carroms_screen(source: str) -> bool:
        normalized = re.sub(r"[\s_-]+", "", source.casefold())
        return "carroms" in normalized

    def _is_current_match_details_screen(self, source: str) -> bool:
        if not self._is_carroms_screen(source) or "tab " not in source.casefold():
            return False
        labels = [" ".join(label.casefold().split()) for label in self._labels(source)]
        has_two_sides = self._has_two_match_sides(source)
        has_selected_set = any(
            re.search(r"\bset\s+[1-3]\b", label) for label in labels
        )
        return has_two_sides and has_selected_set

    def _is_completed_results_screen(self, source: str) -> bool:
        has_result_tab = any(
            re.search(
                r"\b(?:info|summary|squads|logs|photos)\s+tab\s+[1-5]\s+of\s+5\b",
                " ".join(label.casefold().split()),
            )
            for label in self._labels(source)
        )
        return (
            self._is_carroms_screen(source)
            and has_result_tab
        )

    def _is_carroms_resume_card(self, source: str) -> bool:
        normalized = source.casefold()
        return "carroms" in normalized and (
            "continue scoring" in normalized or "resume" in normalized
        )

    def _is_carroms_match_context(self, source: str) -> bool:
        normalized = source.casefold()
        return (
            self._is_completed_results_screen(source)
            or self._is_current_match_details_screen(source)
            or (
                self._is_carroms_screen(source)
                and any(
                    marker in normalized
                    for marker in ("match confirmation", "start set", "match toss")
                )
            )
        )

    @staticmethod
    def _is_entry_overlay(source: str) -> bool:
        try:
            root = ElementTree.fromstring(source)
        except ElementTree.ParseError as exc:
            raise AssertionError("Could not read the app UI hierarchy") from exc
        has_dialog_pane = any(
            node.attrib.get("pane-title", "").casefold() == "dialog"
            for node in root.iter()
        )
        has_player_stats_card = any(
            (node.attrib.get("content-desc", "") or node.attrib.get("text", ""))
            .strip()
            .casefold()
            == "player stats"
            for node in root.iter()
        )
        has_close_button = any(
            (node.attrib.get("content-desc", "") or node.attrib.get("text", ""))
            .strip()
            .casefold()
            == "close"
            and node.attrib.get("clickable", "false").casefold() == "true"
            and node.attrib.get("enabled", "true").casefold() == "true"
            and node.attrib.get("displayed", "true").casefold() == "true"
            for node in root.iter()
        )
        return has_dialog_pane or (has_player_stats_card and has_close_button)

    def _dismiss_entry_dialog(self) -> None:
        source = self.driver.page_source
        if not self._is_entry_overlay(source):
            return

        root = ElementTree.fromstring(source)
        window = self.driver.get_window_size()

        for control_label in ("close", "dismiss"):
            for node in root.iter():
                label = (
                    node.attrib.get("content-desc", "")
                    or node.attrib.get("text", "")
                ).strip().casefold()
                if (
                    label != control_label
                    or node.attrib.get("clickable", "false").casefold() != "true"
                    or node.attrib.get("enabled", "true").casefold() != "true"
                    or node.attrib.get("displayed", "true").casefold() != "true"
                ):
                    continue
                bounds = re.fullmatch(
                    r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                    node.attrib.get("bounds", ""),
                )
                if not bounds:
                    continue
                left, top, right, bottom = map(int, bounds.groups())
                self.driver.execute_script(
                    "mobile: clickGesture",
                    {
                        "x": (left + right) // 2,
                        "y": (top + bottom) // 2,
                    },
                )
                self.wait.until(
                    lambda _driver: not self._is_entry_overlay(
                        self.driver.page_source
                    ),
                    "App overlay did not close before My Matches navigation",
                )
                return

        for node in root.iter():
            if (
                node.attrib.get("clickable", "false").casefold() != "true"
                or node.attrib.get("enabled", "true").casefold() != "true"
                or node.attrib.get("displayed", "true").casefold() != "true"
                or node.attrib.get("text")
                or node.attrib.get("content-desc")
            ):
                continue
            bounds = re.fullmatch(
                r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                node.attrib.get("bounds", ""),
            )
            if not bounds:
                continue
            left, top, right, bottom = map(int, bounds.groups())
            if (
                left < window["width"] * 0.85
                or right > window["width"]
                or top > window["height"] * 0.25
                or right - left > window["width"] * 0.15
                or bottom - top > window["height"] * 0.1
            ):
                continue

            self.driver.execute_script(
                "mobile: clickGesture",
                {"x": (left + right) // 2, "y": (top + bottom) // 2},
            )
            self.wait.until(
                lambda _driver: not self._is_entry_overlay(self.driver.page_source),
                "App overlay did not close before My Matches navigation",
            )
            return

        raise TimeoutException(
            "Could not locate the close control for the blocking app overlay"
        )

    @classmethod
    def _current_user_is_assigned_scorer(cls, source: str) -> bool:
        return any(
            re.search(
                r"\bscorer\s+you\b",
                " ".join(label.casefold().split()),
            )
            for label in cls._labels(source)
        )

    @staticmethod
    def _active_carroms_set_number(source: str) -> int | None:
        for label in CarromsPlayNowScoring._labels(source):
            normalized = " ".join(label.casefold().split())
            if "carroms" in normalized or re.search(
                r"\bset\s+[1-3]\s+(?:not started|finished)\b",
                normalized,
            ):
                match = re.search(r"\bset\s+([1-3])\b", normalized)
                if match:
                    return int(match.group(1))
        return None

    def _click_carroms_scheduled_action(self, max_swipes: int = 6) -> None:
        """Start a visible match action only when its card is for Carroms."""
        window = self.driver.get_window_size()
        action_pattern = re.compile(r"\b(go for toss|start playing|resume)\b", re.IGNORECASE)

        for attempt in range(max_swipes + 1):
            root = ElementTree.fromstring(self.driver.page_source)
            parents = {child: parent for parent in root.iter() for child in parent}
            for action in root.iter():
                label = " ".join(
                    action.attrib.get(key, "") for key in ("text", "content-desc")
                )
                if (
                    not action_pattern.search(label)
                    or action.attrib.get("displayed", "true").casefold() != "true"
                    or action.attrib.get("clickable", "false").casefold() != "true"
                    or action.attrib.get("enabled", "true").casefold() != "true"
                ):
                    continue
                bounds = re.fullmatch(
                    r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                    action.attrib.get("bounds", ""),
                )
                if not bounds:
                    continue
                left, top, right, bottom = map(int, bounds.groups())
                if bottom <= 0 or top >= window["height"]:
                    continue

                ancestor = parents.get(action)
                while ancestor is not None:
                    card_text = " ".join(
                        (node.attrib.get(key) or "")
                        for node in ancestor.iter()
                        for key in ("text", "content-desc")
                    )
                    card_bounds = re.fullmatch(
                        r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                        ancestor.attrib.get("bounds", ""),
                    )
                    if card_bounds and re.search(
                        r"carroms",
                        card_text,
                        re.IGNORECASE,
                    ):
                        card_left, card_top, card_right, card_bottom = map(
                            int, card_bounds.groups()
                        )
                        if (
                            card_right - card_left >= window["width"] * 0.75
                            and (card_right - card_left) * (card_bottom - card_top)
                            <= window["width"] * window["height"] * 0.7
                        ):
                            self.driver.execute_script(
                                "mobile: clickGesture",
                                {"x": (left + right) // 2, "y": (top + bottom) // 2},
                            )
                            self.wait.until(
                                lambda _driver: self._is_carroms_match_context(
                                    self.driver.page_source
                                )
                                or self._is_carroms_resume_card(
                                    self.driver.page_source
                                ),
                                "Carroms match action did not open a recognized match screen",
                            )
                            return
                    ancestor = parents.get(ancestor)

            if attempt < max_swipes:
                self.driver.swipe(
                    window["width"] // 2,
                    round(window["height"] * 0.8),
                    window["width"] // 2,
                    round(window["height"] * 0.35),
                    450,
                )

        raise TimeoutException(
            "No actionable Carroms match was found in My Matches > Upcoming; "
            "refusing to start a match from another sport."
        )

    def _click_carroms_control(self, label: str) -> None:
        root = ElementTree.fromstring(self.driver.page_source)
        for node in root.iter():
            node_label = " ".join(
                (node.attrib.get(key) or "")
                for key in ("text", "content-desc")
            ).strip()
            if (
                node_label.casefold() != label.casefold()
                or node.attrib.get("displayed", "true").casefold() != "true"
                or (
                    node.attrib.get("clickable", "false").casefold() != "true"
                    and label.casefold() != "match settings"
                )
                or node.attrib.get("enabled", "true").casefold() != "true"
            ):
                continue
            bounds = re.fullmatch(
                r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                node.attrib.get("bounds", ""),
            )
            if not bounds:
                continue
            left, top, right, bottom = map(int, bounds.groups())
            self.driver.execute_script(
                "mobile: clickGesture",
                {
                    "x": (left + right) // 2,
                    "y": (top + bottom) // 2,
                },
            )
            return

        self._click_carroms_control_natively(label)

    def _click_carroms_control_natively(self, label: str) -> None:
        for locator in (
            (AppiumBy.ACCESSIBILITY_ID, label),
            (
                AppiumBy.ANDROID_UIAUTOMATOR,
                f'new UiSelector().text("{label}")',
            ),
        ):
            for element in self.driver.find_elements(*locator):
                if element.is_displayed() and element.is_enabled():
                    element.click()
                    return

        raise TimeoutException(f"Carroms {label!r} control was not visible")

    def _open_match_tools(self) -> None:
        self._click_carroms_control("Match settings")

    def open_first_scheduled_match(self) -> None:
        """Open an actionable Carroms match, never another sport's first card."""
        self._dismiss_entry_dialog()
        source = self.driver.page_source

        if self._is_carroms_match_context(source):
            return

        already_on_matches = (
            "my matches" in source.casefold()
            and "upcoming" in source.casefold()
            and any(self._visible(locator) for locator in self.UPCOMING_TAB_LOCATORS)
        )
        if not already_on_matches:
            navigation = LogoutPage(self.driver)
            navigation.go_to_home()
            navigation.open_profile_drawer()
            self._click_first_while_scrolling(
                self.MY_MATCHES_LOCATORS,
                "My Matches",
            )
            self.wait.until(
                lambda _driver: (
                    "my matches" in self.driver.page_source.casefold()
                    and any(
                        self._visible(locator)
                        for locator in self.UPCOMING_TAB_LOCATORS
                    )
                ),
                "My Matches screen did not show an Upcoming tab",
            )

        self._click_first(self.UPCOMING_TAB_LOCATORS, "Upcoming tab in My Matches")
        self._click_carroms_scheduled_action()

    def complete_toss(self) -> None:
        """Start the confirmed Carroms match directly; this UI has no toss screen."""
        source = self.driver.page_source
        if self._is_carroms_screen(source) and "match confirmation" in source.casefold():
            self._click_carroms_control("Start playing")
            try:
                WebDriverWait(
                    self.driver,
                    get_short_wait_timeout_seconds(),
                ).until(
                    lambda driver: self._is_current_match_details_screen(
                        driver.page_source
                    ),
                    "Start playing did not open the Carroms score screen",
                )
            except TimeoutException:
                source = self.driver.page_source
                if self._is_current_match_details_screen(source):
                    return
                if (
                    not self._is_carroms_screen(source)
                    or "match confirmation" not in source.casefold()
                ):
                    raise
                self._click_carroms_control_natively("Start playing")
                self.wait.until(
                    lambda driver: self._is_current_match_details_screen(
                        driver.page_source
                    ),
                    "Start playing did not open the Carroms score screen",
                )
            return
        if self._is_current_match_details_screen(source):
            return
        raise AssertionError(
            "Carroms does not expose a recognized confirmed-match Start playing "
            "control or live score screen; no non-Carroms toss action was attempted."
        )

    def _start_unstarted_carroms_set_if_needed(self) -> None:
        source = self.driver.page_source
        if "not started" not in source.casefold():
            return

        set_number = self._active_carroms_set_number(source)
        start_locators = {
            1: self.START_SET_ONE_LOCATORS,
            2: self.START_SET_TWO_LOCATORS,
            3: self.START_SET_THREE_LOCATORS,
        }.get(set_number)
        if start_locators is None:
            raise AssertionError("Could not identify the unstarted Carroms set")
        self._click_carroms_control(f"Start set {set_number}")

    @staticmethod
    def _selected_carroms_set_is_finished(source: str, set_number: int) -> bool:
        return any(
            re.search(
                rf"\bset\s+{set_number}\s+finished\b",
                " ".join(label.casefold().split()),
            )
            for label in CarromsPlayNowScoring._labels(source)
        )

    def _live_carroms_player_scores(self) -> dict[str, int]:
        scores = self._active_set_score_map(self.driver.page_source)
        if scores is None:
            raise TimeoutException(
                "Could not read both players' current points from the Carroms score card"
            )
        return scores

    def _click_carroms_point_and_wait_for_score_change(
        self,
        username: str,
        *,
        undo: bool = False,
    ) -> dict[str, int]:
        before = self._live_carroms_player_scores()
        key = username.casefold()
        if key not in before:
            raise AssertionError(
                f"Carroms score card does not contain player {username!r}"
            )

        self._click_point_for_player(username, undo=undo)

        def score_increased(_driver):
            current = self._active_set_score_map(self.driver.page_source)
            if current is None or set(current) != set(before):
                return False
            if undo and current[key] < before[key]:
                return current
            if not undo and current[key] > before[key]:
                return current
            return False

        return self.wait.until(
            score_increased,
            (
                f"Undoing an extra point for {username} did not update the live score"
                if undo
                else f"Scoring a point for {username} did not update the live score"
            ),
        )

    def _score_carroms_side_to_target(self, username: str, target: int) -> None:
        key = username.casefold()
        while True:
            scores = self._live_carroms_player_scores()
            if key not in scores:
                raise AssertionError(
                    f"Carroms score card does not contain player {username!r}"
                )
            if scores[key] == target:
                return
            self._click_carroms_point_and_wait_for_score_change(
                username,
                undo=scores[key] > target,
            )

    def _score_one_carroms_set(
        self,
        self_username: str,
        opponent_username: str,
        *,
        use_pro_points: bool = False,
    ) -> None:
        """Resume the selected Carroms set and score it to 7-3."""
        self._start_unstarted_carroms_set_if_needed()
        source = self.driver.page_source
        if "paused" in source.casefold():
            self._click_first_while_scrolling(
                self.CARROMS_RESUME_LOCATORS,
                "Resume paused Carroms set",
            )
            source = self.driver.page_source

        scores = self._live_carroms_player_scores()
        expected_names = {self_username.casefold(), opponent_username.casefold()}
        if set(scores) != expected_names:
            raise AssertionError(
                "Carroms score card player names changed: "
                f"expected {sorted(expected_names)}, found {sorted(scores)}"
            )

        target_scores = {
            self_username.casefold(): self.PLAY_NOW_SET_SCORE,
            opponent_username.casefold(): self.PLAY_NOW_OPPONENT_SCORE,
        }

        set_number = self._active_carroms_set_number(source)
        if set_number is not None and self._selected_carroms_set_is_finished(
            source,
            set_number,
        ):
            if scores != target_scores:
                raise AssertionError(
                    "The selected Carroms set is finished with an unexpected score: "
                    f"{scores}"
                )
            return

        if use_pro_points and all(score == 0 for score in scores.values()):
            if self._score_set_two_pro_points(self_username, opponent_username):
                scores = self._live_carroms_player_scores()
                if set(scores) != expected_names:
                    raise AssertionError(
                        "Carroms score card player names changed after Pro scoring: "
                        f"expected {sorted(expected_names)}, found {sorted(scores)}"
                    )

        self._score_carroms_side_to_target(
            opponent_username,
            target_scores[opponent_username.casefold()],
        )
        self._score_carroms_side_to_target(
            self_username,
            target_scores[self_username.casefold()],
        )
        self._end_set(self_username, opponent_username)

    def score_play_now_match(
        self,
        self_username: str,
        opponent_username: str,
    ) -> None:
        """Win the required Carroms sets using ordinary point controls."""
        self.winner_name = self_username
        self.player_names.update((self_username, opponent_username))
        active_set = self._active_carroms_set_number(self.driver.page_source)
        if active_set not in (1, 2, 3):
            raise AssertionError("Could not identify the selected Carroms set")

        if active_set == 1:
            self._score_one_carroms_set(self_username, opponent_username)
            self._review_match_settings_after_first_set()
            self._click_first_while_scrolling(
                self.SET_TWO_LOCATORS,
                "Set 2 tab",
            )
            active_set = 2
        self._score_one_carroms_set(
            self_username,
            opponent_username,
            use_pro_points=active_set == 2,
        )
        if active_set == 2 and self._is_carroms_screen(self.driver.page_source):
            self._finish_match()
            return
        self._finish_match()

    def _assert_carroms_winning_score(self, tab_name: str, text: str) -> None:
        normalized = text.casefold()
        scores = re.findall(
            rf"\b{self.PLAY_NOW_SET_SCORE}\s*(?:[-:\u2013\u2014])\s*"
            rf"{self.PLAY_NOW_OPPONENT_SCORE}\b",
            normalized,
        )
        table_scores = self._set_by_set_has_target_scores(normalized)
        points_per_set = re.search(
            rf"points per set.*?\bs1\b.*?\b{self.PLAY_NOW_SET_SCORE}\b"
            rf".*?\b{self.PLAY_NOW_OPPONENT_SCORE}\b"
            rf".*?\bs2\b.*?\b{self.PLAY_NOW_SET_SCORE}\b"
            rf".*?\b{self.PLAY_NOW_OPPONENT_SCORE}\b",
            normalized,
            flags=re.DOTALL,
        )
        assert len(scores) >= 2 or points_per_set or table_scores, (
            f"{tab_name} does not show both expected Carroms set scores "
            f"({self.PLAY_NOW_SET_SCORE}-{self.PLAY_NOW_OPPONENT_SCORE}); "
            f"found {len(scores)}"
        )

    def _audit_carroms_result_tab(self, locators, tab_name: str) -> str:
        self._click_tab_while_scrolling_horizontally(locators, f"{tab_name} tab")
        return "\n".join(self.audit_visible_ui_to_end(tab_name)).casefold()

    def verify_play_now_completed_match(self) -> None:
        """Verify Carroms match data and every completed-result tab."""
        self._click_tab_while_scrolling_horizontally(
            self.INFO_TAB_LOCATORS,
            "Info tab",
        )
        if not self.verify_info_ui_and_match_data():
            raise AssertionError("Carroms Info tab or match data is missing")
        self.audit_visible_ui_to_end("Info")

        summary = self._audit_carroms_result_tab(
            self.PLAY_NOW_SUMMARY_LOCATORS,
            "Summary",
        )
        self._assert_contains_winner("Summary", summary)
        self._assert_carroms_winning_score("Summary", summary)

        squads = self._audit_carroms_result_tab(
            self.SQUADS_TAB_LOCATORS,
            "Squads",
        )
        assert self.winner_name and self.winner_name.casefold() in squads, (
            "Squads does not show the selected Carroms scorer"
        )

        logs = self._audit_carroms_result_tab(self.LOGS_TAB_LOCATORS, "Logs")
        self._assert_contains_winner("Logs", logs)
        assert "point" in logs, "Logs contains no Carroms point records"

        photos = self._audit_carroms_result_tab(
            self.PHOTOS_TAB_LOCATORS,
            "Photos",
        )
        upload_locators = (
            (
                AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().descriptionContains("Upload Image")',
            ),
            (
                AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().textContains("Upload Image")',
            ),
        )
        assert "upload image" in photos or any(
            element.is_displayed()
            for locator in upload_locators
            for element in self.driver.find_elements(*locator)
        ), "Upload Image is not available on the Photos tab"

    def complete_match_scoring_flow(self) -> None:
        """Resume or start an actionable Carroms match and verify its result."""
        source = self.driver.page_source
        if self._is_completed_results_screen(source):
            self._remember_match_people(source)
            self.verify_play_now_completed_match()
            return

        if not self._is_carroms_match_context(source):
            self.open_first_scheduled_match()
            source = self.driver.page_source

        if "match confirmation" in source.casefold():
            if not self._current_user_is_assigned_scorer(source):
                self.confirm_scorer()
            self.complete_toss()
        elif self._is_carroms_resume_card(source):
            self._click_first(self.CARROMS_RESUME_LOCATORS, "Resume Carroms scoring")
            self.wait.until(
                lambda _driver: self._is_current_match_details_screen(
                    self.driver.page_source
                ),
                "Resume did not reopen the Carroms score screen",
            )
        elif not self._is_current_match_details_screen(source):
            raise AssertionError(
                "Could not resume a confirmed Carroms match or identify its score screen"
            )

        self._remember_match_people()
        self._click_first_while_scrolling(self.SCORE_TAB_LOCATORS, "Carroms Score tab")
        live_scores = self._live_carroms_player_scores()
        self.player_names.update(live_scores)
        if not self.winner_name:
            self.winner_name = next(iter(live_scores))
        self_username = next(
            (
                name
                for name in live_scores
                if name.casefold() == self.winner_name.casefold()
            ),
            None,
        )
        if not self_username:
            raise AssertionError(
                "The selected Carroms scorer is not listed on the score card: "
                f"scorer={self.winner_name}, players={sorted(live_scores)}"
            )
        opponent_username = next(
            name for name in live_scores if name.casefold() != self_username.casefold()
        )
        self.score_play_now_match(self_username, opponent_username)


def main() -> None:
    """Run Carroms scoring on the first actionable match in My Matches."""
    require_destructive_opt_in()
    config = AppiumConfig.from_env()
    driver = get_driver(config)
    scoring = CarromsPlayNowScoring(driver)
    try:
        driver.activate_app(config.app_package)
        scoring.complete_match_scoring_flow()
        print(
            "Carroms match scoring completed: "
            f"winner={scoring.winner_name}, "
            f"players={sorted(scoring.player_names)}"
        )
    except Exception as exc:
        LOGGER.exception("Carroms match-scoring flow failed")
        artifact_dir = Path("screenshots")
        artifact_dir.mkdir(parents=True, exist_ok=True)
        try:
            (artifact_dir / "carroms_playnow_scoring_failure.log").write_text(
                "".join(traceback.format_exception(exc)),
                encoding="utf-8",
            )
        except OSError:
            LOGGER.exception("Could not save Carroms scoring failure log")
        try:
            driver.save_screenshot(
                str(artifact_dir / "carroms_playnow_scoring_failure.png")
            )
        except (OSError, WebDriverException):
            LOGGER.exception("Could not save Carroms scoring failure screenshot")
        try:
            root = ElementTree.fromstring(driver.page_source)
            (artifact_dir / "carroms_playnow_scoring_failure.xml").write_text(
                ElementTree.tostring(root, encoding="unicode"),
                encoding="utf-8",
            )
        except (OSError, ElementTree.ParseError, WebDriverException):
            LOGGER.exception("Could not save Carroms scoring UI hierarchy")
        raise
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
