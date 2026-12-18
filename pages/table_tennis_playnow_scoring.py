"""Page object for scoring a scheduled Table Tennis set match."""

from __future__ import annotations

import logging
import re
import traceback
from pathlib import Path
from xml.etree import ElementTree

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException, WebDriverException

from drivers.driver_manager import get_driver
from utils.configuration import AppiumConfig
from utils.safety import require_destructive_opt_in
from pages.badminton_playnow_scoring import BadmintonPlayNowScoring


LOGGER = logging.getLogger(__name__)


class TableTennisPlayNowScoring(BadmintonPlayNowScoring):
    """Run the Play Now scoring flow for Table Tennis without selecting other sports."""

    SPORT_NAME = "Table Tennis"
    SPORT_COMPACT_NAME = "tabletennis"
    SCHEDULED_CARD_PATTERN = r"table\s*tennis|tabletennis"
    PLAY_NOW_SET_SCORE = 7
    PLAY_NOW_OPPONENT_SCORE = 3
    PRO_MODE_POINTS_PER_SET = 2
    STATS_TAB_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Stats")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("Stats")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Stats")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("Stats")'),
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

    def _is_table_tennis_screen(self, source: str | None = None) -> bool:
        normalized = re.sub(r"[\s_-]+", "", (source or self.driver.page_source).casefold())
        return self.SPORT_COMPACT_NAME in normalized

    def _is_current_match_details_screen(self, source: str) -> bool:
        if not self._is_table_tennis_screen(source) or "tab " not in source.casefold():
            return False
        if not self._has_two_match_sides(source):
            return False
        try:
            root = ElementTree.fromstring(source)
            labels = (
                node.attrib.get("content-desc", "") or node.attrib.get("text", "")
                for node in root.iter()
            )
        except ElementTree.ParseError:
            labels = (source,)

        for label in labels:
            normalized = " ".join(label.casefold().split())
            if (
                re.search(r"\b\d+\s*[–—-]\s*\d+\s+sets\b", normalized)
            ):
                return True
        return False

    @staticmethod
    def _is_match_decided_screen(source: str) -> bool:
        normalized = source.casefold()
        return "match decided" in normalized and "finish match" in normalized

    def _is_completed_results_screen(self, source: str) -> bool:
        normalized = source.casefold()
        return (
            self._is_table_tennis_screen(source)
            and "summary" in normalized
            and "tab 2 of 6" in normalized
        )

    @classmethod
    def _active_set_score_map(cls, source: str) -> dict[str, int] | None:
        scores = super()._active_set_score_map(source)
        if scores is None:
            return None

        normalized_scores: dict[str, int] = {}
        for player, score in scores.items():
            parts = player.split()
            if (
                len(parts) > 1
                and len(parts[0]) == 1
                and parts[0].casefold() == parts[1][0].casefold()
            ):
                player = " ".join(parts[1:])
            normalized_scores[player.casefold()] = score
        return normalized_scores

    @classmethod
    def _score_side_matches_scorer(cls, score_side: str, scorer: str) -> bool:
        if cls._score_player_names_match(score_side, scorer):
            return True

        username = re.fullmatch(r"user([\w.-]+)", scorer.strip(), re.IGNORECASE)
        if not username:
            return False
        side_tokens = re.findall(r"[\w.-]+", score_side.casefold())
        return username.group(1).casefold() in side_tokens

    @classmethod
    def _active_play_now_set_number(cls, source: str) -> int | None:
        """Read the selected Table Tennis set from the match header."""
        try:
            root = ElementTree.fromstring(source)
            labels = (
                node.attrib.get("content-desc", "") or node.attrib.get("text", "")
                for node in root.iter()
            )
        except ElementTree.ParseError:
            labels = (source,)

        for label in labels:
            normalized = " ".join(label.casefold().split())
            match = re.search(r"\bset\s+([12])\b", normalized)
            if match:
                is_match_header = cls.SPORT_COMPACT_NAME in re.sub(
                    r"[\s_-]+",
                    "",
                    normalized,
                )
                is_set_card = (
                    "not started" in normalized
                    or "finished" in normalized
                    or re.search(r"\b\d{2}:\d{2}\b", normalized) is not None
                )
                if is_match_header or is_set_card:
                    return int(match.group(1))
        return None

    def _click_table_tennis_scheduled_action(self, max_swipes: int = 6) -> None:
        """Click an action only when its containing scheduled-match card is Table Tennis."""
        window = self.driver.get_window_size()
        action_pattern = re.compile(r"\b(go for toss|start playing)\b", re.IGNORECASE)

        for attempt in range(max_swipes + 1):
            root = ElementTree.fromstring(self.driver.page_source)
            parents = {child: parent for parent in root.iter() for child in parent}
            for action in root.iter():
                label = " ".join(
                    (action.attrib.get(key) or "")
                    for key in ("text", "content-desc")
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
                        self.SCHEDULED_CARD_PATTERN,
                        card_text,
                        re.IGNORECASE,
                    ):
                        card_left, card_top, card_right, card_bottom = map(
                            int, card_bounds.groups()
                        )
                        card_area = (card_right - card_left) * (
                            card_bottom - card_top
                        )
                        if (
                            card_right - card_left >= window["width"] * 0.75
                            and card_area <= window["width"] * window["height"] * 0.7
                        ):
                            self.driver.execute_script(
                                "mobile: clickGesture",
                                {
                                    "x": (left + right) // 2,
                                    "y": (top + bottom) // 2,
                                },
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
            f"No actionable {self.SPORT_NAME} match was found in My Matches > Upcoming; "
            "refusing to start a match from another sport."
        )

    def open_first_scheduled_match(self) -> None:
        """Open a Table Tennis scheduled match, never another sport's first card."""
        source = self.driver.page_source
        if "match confirmation" in source.casefold():
            if self._is_table_tennis_screen(source):
                return
            raise AssertionError(
                "Current Match Confirmation is not a Table Tennis match; "
                "refusing to score another sport."
            )

        if self._is_table_tennis_screen(source) and (
            "tab " in source.casefold()
            or "match toss" in source.casefold()
        ):
            return

        already_on_matches = (
            "scheduled" in source.casefold()
            and any(self._visible(locator) for locator in self.UPCOMING_TAB_LOCATORS)
        )
        if not already_on_matches:
            self._click_first(self.PROFILE_ICON_LOCATORS, "Profile icon")
            self._click_first(self.MY_MATCHES_LOCATORS, "My Matches")

        self._click_first(self.UPCOMING_TAB_LOCATORS, "Upcoming tab in My Matches")
        self._click_table_tennis_scheduled_action()

    @staticmethod
    def _start_playing_enabled(source: str) -> bool:
        root = ElementTree.fromstring(source)
        return any(
            " ".join(
                (node.attrib.get(key) or "")
                for key in ("text", "content-desc")
            ).strip().casefold()
            == "start playing"
            and node.attrib.get("enabled", "true").casefold() == "true"
            and node.attrib.get("displayed", "true").casefold() == "true"
            for node in root.iter()
        )

    def _select_table_tennis_toss_choice(self, choice: str = "Court") -> None:
        """Select Court or Serve from the labeled Table Tennis toss controls."""
        root = ElementTree.fromstring(self.driver.page_source)
        for node in root.iter():
            label = " ".join(
                (node.attrib.get(key) or "")
                for key in ("text", "content-desc")
            ).strip()
            if (
                label.casefold() != choice.casefold()
                or node.attrib.get("displayed", "true").casefold() != "true"
                or node.attrib.get("clickable", "false").casefold() != "true"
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
                {"x": (left + right) // 2, "y": (top + bottom) // 2},
            )
            return
        raise TimeoutException(
            f"Enabled {self.SPORT_NAME} toss choice {choice!r} was not visible"
        )

    def complete_toss(self) -> None:
        """Complete the toss and wait for the Table Tennis choice to enable play."""
        source = self.driver.page_source
        if "match toss" not in source.casefold():
            super().complete_toss()
            return

        if any(self._visible(locator) for locator in self.GO_FOR_TOSS_LOCATORS):
            self._click_first(self.GO_FOR_TOSS_LOCATORS, "Go For Toss")
            source = self.driver.page_source
        if "coin flipped" not in source.casefold():
            self._click(self.FLIP_COIN)
            self.wait.until(
                lambda _driver: "coin flipped"
                in self.driver.page_source.casefold(),
                "Coin flip did not complete",
            )
            source = self.driver.page_source

        if "what did " not in source.casefold() and "toss result" not in source.casefold():
            self._select_toss_winner()
            source = self.driver.page_source

        if not self._start_playing_enabled(source):
            self._select_table_tennis_toss_choice("Court")
            self.wait.until(
                lambda _driver: self._start_playing_enabled(self.driver.page_source),
                "Selecting Court did not enable Start Playing",
            )
        self._click_first_while_scrolling(
            self.START_SCORE_PLAYING_LOCATORS,
            "Start Playing control on completed toss",
        )
        self.wait.until(
            lambda _driver: "match toss"
            not in self.driver.page_source.casefold(),
            "Start Playing did not leave the toss screen",
        )

    def _live_table_tennis_player_scores(self) -> dict[str, int]:
        """Read both sides and their current points from the live score card."""
        scores = self._active_set_score_map(self.driver.page_source)
        if scores is None:
            raise TimeoutException(
                f"Could not read both sides and current points from the "
                f"{self.SPORT_NAME} score card"
            )
        return scores

    def _prepare_live_score_card(self) -> None:
        """Use Quick for Set 1 and start an unstarted set before reading scores."""
        selected_set = self._selected_table_tennis_set_number(
            self.driver.page_source
        )
        if selected_set == 1:
            self._click_first_while_scrolling(
                self.QUICK_MODE_LOCATORS,
                "Quick mode for Table Tennis Set 1",
            )
        self._start_unstarted_set_if_needed()
        self.wait.until(
            lambda _driver: self._active_set_score_map(self.driver.page_source)
            is not None,
            "Starting Table Tennis scoring did not expose both players and points",
        )

    def _selected_table_tennis_set_number(self, source: str) -> int | None:
        for set_number, locators in (
            (1, self.START_SET_ONE_LOCATORS),
            (2, self.START_SET_TWO_LOCATORS),
        ):
            if any(self._visible(locator) for locator in locators):
                return set_number
        return self._active_play_now_set_number(source)

    def _start_unstarted_set_if_needed(self) -> None:
        """Start the selected Table Tennis set using its header/card set number."""
        source = self.driver.page_source
        if "not started" not in source.casefold():
            return

        if self._active_set_score_map(source) is not None and any(
            self._visible(locator) for locator in self.ADD_POINT_LOCATORS
        ):
            return

        set_number = self._selected_table_tennis_set_number(source)
        if set_number == 1:
            locators, label = self.START_SET_ONE_LOCATORS, "Start set 1"
        elif set_number == 2:
            locators, label = self.START_SET_TWO_LOCATORS, "Start set 2"
        else:
            raise AssertionError(
                "Could not determine which unstarted Table Tennis set is selected"
            )
        self._click_first_while_scrolling(locators, label)

    def _score_one_set(
        self,
        self_username: str,
        opponent_username: str,
        *,
        use_pro_mode_points: bool = False,
    ) -> None:
        """Resume from displayed Table Tennis points and finish the set at 7-3."""
        self._start_unstarted_set_if_needed()
        source = self.driver.page_source
        scores = self._live_table_tennis_player_scores()
        by_name = {name.casefold(): score for name, score in scores.items()}
        expected_names = {self_username.casefold(), opponent_username.casefold()}
        if set(by_name) != expected_names:
            raise AssertionError(
                f"{self.SPORT_NAME} score card player names changed: "
                f"expected {sorted(expected_names)}, found {sorted(by_name)}"
            )

        targets = {
            self_username.casefold(): self.PLAY_NOW_SET_SCORE,
            opponent_username.casefold(): self.PLAY_NOW_OPPONENT_SCORE,
        }
        if self._selected_set_is_finished(source):
            if by_name != targets:
                raise AssertionError(
                    "The selected Table Tennis set is already finished with "
                    f"an unexpected score: {by_name}"
                )
            return

        if use_pro_mode_points and all(score == 0 for score in by_name.values()):
            self._score_set_two_pro_points(self_username, opponent_username)

        self._score_side_to_target(
            opponent_username,
            targets[opponent_username.casefold()],
        )
        self._score_side_to_target(
            self_username,
            targets[self_username.casefold()],
        )
        self._end_set(self_username, opponent_username)

    def _score_side_to_target(self, player: str, target: int) -> None:
        """Score or undo one point at a time until the live score equals target."""
        key = player.casefold()
        scores = self._live_table_tennis_player_scores()
        if key not in scores:
            raise AssertionError(
                f"{self.SPORT_NAME} live score does not contain side {player!r}"
            )
        side_index = list(scores).index(key)

        while scores[key] != target:
            previous_score = scores[key]
            undo = previous_score > target
            self._click_point_for_player(
                player,
                side_index=side_index,
                undo=undo,
            )

            def updated_score(driver):
                current = self._active_set_score_map(driver.page_source)
                if current is None or key not in current:
                    return False
                if undo and current[key] < previous_score:
                    return current
                if not undo and current[key] > previous_score:
                    return current
                return False

            scores = self.wait.until(
                updated_score,
                (
                    f"Undoing an extra point for {player} did not update "
                    "the live score"
                    if undo
                    else f"Scoring a point for {player} did not update the live score"
                ),
            )

    @classmethod
    def _selected_set_is_finished(cls, source: str) -> bool:
        selected_set = cls._active_play_now_set_number(source)
        if selected_set is None:
            return False
        try:
            root = ElementTree.fromstring(source)
            labels = (
                node.attrib.get("content-desc", "") or node.attrib.get("text", "")
                for node in root.iter()
            )
        except ElementTree.ParseError:
            labels = (source,)
        return any(
            re.search(
                rf"\bset\s+{selected_set}\s+finished\b",
                " ".join(label.casefold().split()),
            )
            for label in labels
        )

    def score_play_now_match(self, self_username: str, opponent_username: str) -> None:
        """Score the selected Table Tennis set and finish any remaining set."""
        self.winner_name = self_username
        self.player_names.update((self_username, opponent_username))
        active_set = self._active_play_now_set_number(self.driver.page_source)
        if active_set not in (1, 2):
            raise AssertionError(f"Could not identify the selected {self.SPORT_NAME} set")

        if active_set == 1:
            self._score_one_set(self_username, opponent_username)
            self._review_match_settings_after_first_set()
            self._click_first_while_scrolling(self.SET_TWO_LOCATORS, "Set 2 tab")
        self._score_one_set(
            self_username,
            opponent_username,
            use_pro_mode_points=True,
        )
        self._finish_match()

    def _assert_winning_score_is_shown(self, tab_name: str, text: str) -> None:
        """Require two completed Table Tennis sets at the configured target scores."""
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
            f"{tab_name} does not show both expected {self.SPORT_NAME} set scores "
            f"({self.PLAY_NOW_SET_SCORE}-{self.PLAY_NOW_OPPONENT_SCORE}); "
            f"found {len(scores)}"
        )

    def _audit_table_tennis_result_tab(self, locators, tab_name: str) -> str:
        self._click_tab_while_scrolling_horizontally(
            locators,
            f"{tab_name} tab",
        )
        return "\n".join(self.audit_visible_ui_to_end(tab_name)).casefold()

    def verify_play_now_completed_match(self) -> None:
        """Verify match data and content across every completed-match tab."""
        self._click_tab_while_scrolling_horizontally(
            self.INFO_TAB_LOCATORS,
            "Info tab",
        )
        if not self.verify_info_ui_and_match_data():
            raise AssertionError(f"{self.SPORT_NAME} Info tab or match data is missing")
        self.audit_visible_ui_to_end("Info")

        summary = self._audit_table_tennis_result_tab(
            self.PLAY_NOW_SUMMARY_LOCATORS,
            "Summary",
        )
        self._assert_contains_winner("Summary", summary)
        self._assert_winning_score_is_shown("Summary", summary)

        self._audit_table_tennis_result_tab(self.STATS_TAB_LOCATORS, "Stats")

        squads = self._audit_table_tennis_result_tab(
            self.SQUADS_TAB_LOCATORS,
            "Squads",
        )
        assert self.winner_name and self.winner_name.casefold() in squads, (
            "Squads does not show the selected scorer"
        )

        logs = self._audit_table_tennis_result_tab(self.LOGS_TAB_LOCATORS, "Logs")
        self._assert_contains_winner("Logs", logs)
        assert "point" in logs or "ace" in logs, (
            f"Logs contains no {self.SPORT_NAME} point records"
        )

        photos = self._audit_table_tennis_result_tab(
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
        """Score two Table Tennis sets 7-3 and verify the resulting match tabs."""
        source = self.driver.page_source
        if self._is_completed_results_screen(source):
            self._remember_match_people(source)
            self.verify_play_now_completed_match()
            return
        if self._is_match_decided_screen(source):
            self._finish_match()
            return

        already_scoring = (
            self._is_table_tennis_screen(source)
            and (
                (
                    "info" in source.casefold()
                    and ("match id" in source.casefold() or "start set 1" in source.casefold())
                )
                or ("tab " in source.casefold() and "point" in source.casefold())
                or self._is_current_match_details_screen(source)
            )
        )
        if not already_scoring:
            self.open_first_scheduled_match()
            if not self._is_current_match_details_screen(self.driver.page_source):
                self.confirm_scorer()
                self.complete_toss()

        source = self.driver.page_source
        modern_score_ui = "tab " in source.casefold() and self._is_table_tennis_screen(source)
        if not self.verify_info_ui_and_match_data():
            raise AssertionError(
                f"{self.SPORT_NAME} Score Info tab or match data is missing"
            )
        self.open_live_scoring()

        if not modern_score_ui:
            self.score_winning_set()
            self.score_winning_set()
            self._click(self.FINISH_MATCH)
            self.verify_completed_match_tabs()
            return

        if not self.winner_name:
            self._remember_match_people()
        self_username = self.winner_name
        self._prepare_live_score_card()
        live_scores = self._live_table_tennis_player_scores()
        self.player_names.update(live_scores)
        matching_self_side = next(
            (
                name
                for name in live_scores
                if self_username
                and self._score_side_matches_scorer(name, self_username)
            ),
            None,
        )
        if not matching_self_side:
            raise AssertionError(
                f"The selected scorer is not listed on the live {self.SPORT_NAME} score card: "
                f"scorer={self_username}, players={sorted(live_scores)}"
            )
        self_username = matching_self_side
        opponent_username = next(
            (
                name
                for name in live_scores
                if name.casefold() != (self_username or "").casefold()
            ),
            None,
        )
        if not self_username or not opponent_username:
            raise AssertionError(
                f"Could not identify both players in the {self.SPORT_NAME} match"
            )
        self.score_play_now_match(self_username, opponent_username)


def main() -> None:
    """Run Table Tennis scheduled-match scoring on the connected device."""
    require_destructive_opt_in()
    config = AppiumConfig.from_env()
    driver = get_driver(config)
    try:
        driver.activate_app(config.app_package)
        scoring = TableTennisPlayNowScoring(driver)
        scoring.complete_match_scoring_flow()
        print(
            "Table Tennis match scoring completed: "
            f"winner={scoring.winner_name}, "
            f"players={sorted(scoring.player_names)}"
        )
    except Exception as exc:
        LOGGER.exception("Table Tennis match-scoring flow failed")
        artifact_dir = Path("screenshots")
        artifact_dir.mkdir(parents=True, exist_ok=True)
        try:
            (artifact_dir / "table_tennis_playnow_scoring_failure.log").write_text(
                "".join(traceback.format_exception(exc)),
                encoding="utf-8",
            )
        except OSError:
            LOGGER.exception("Could not save Table Tennis scoring failure log")
        try:
            driver.save_screenshot(
                str(artifact_dir / "table_tennis_playnow_scoring_failure.png")
            )
        except (OSError, WebDriverException):
            LOGGER.exception("Could not save Table Tennis scoring failure screenshot")
        try:
            source = driver.page_source
            root = ElementTree.fromstring(source)
            (artifact_dir / "table_tennis_playnow_scoring_failure.xml").write_text(
                ElementTree.tostring(root, encoding="unicode"),
                encoding="utf-8",
            )
        except (OSError, ElementTree.ParseError, WebDriverException):
            LOGGER.exception("Could not save Table Tennis scoring UI hierarchy")
        raise
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
