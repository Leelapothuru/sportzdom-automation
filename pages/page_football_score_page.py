import re
import time

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import (
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.support import expected_conditions as EC

from pages.football_play_page import FootballPlayPage
from utils.football_score_texts import FootballScoreTexts as Texts
from utils.waits import wait_until


class FootballScorePage(FootballPlayPage):
    PLAYER_PICKER = (
        AppiumBy.XPATH,
        "//android.view.View[contains(@content-desc, %s) "
        "and contains(@content-desc, %s)]",
    )
    PLAYER_ROWS = (
        AppiumBy.XPATH,
        "//android.widget.ImageView[@clickable='true']",
    )
    SELECT_PLAYERS_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        Texts.SELECT_PLAYERS,
    )
    PLAYER_SELECTION_CONTINUE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        Texts.CONTINUE,
    )
    SKIP_CHOOSE_CAPTAIN_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        Texts.SKIP_CHOOSE_CAPTAIN,
    )
    CONFIRM_LINEUP_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        Texts.CONFIRM_LINEUP,
    )
    SCORER_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.SELECT_SCORER)
    SET_SCORER_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.SET_AS_SCORER)
    GO_FOR_TOSS_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.GO_FOR_TOSS)
    FLIP_COIN_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.FLIP_COIN)
    GOAL_POST_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.GOAL_POST)
    START_PLAYING_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        Texts.START_PLAYING,
    )
    END_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.END)
    FINISH_MATCH_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        Texts.FINISH_MATCH,
    )
    INFO_TAB = (AppiumBy.XPATH, "//android.view.View[@content-desc=%s]")
    SUMMARY_TAB = (AppiumBy.XPATH, "//android.view.View[@content-desc=%s]")
    SQUADS_TAB = (AppiumBy.XPATH, "//android.view.View[@content-desc=%s]")
    LOGS_TAB = (AppiumBy.XPATH, "//android.view.View[@content-desc=%s]")
    PHOTOS_TAB = (AppiumBy.XPATH, "//android.view.View[@content-desc=%s]")

    FIRST_PLUS_ONE_BUTTON = (
        AppiumBy.XPATH,
        '(//android.widget.Button[@content-desc="%s"])[1]'
        % Texts.SCORE_ONE,
    )
    FOUL_PLUS_BUTTON = (
        AppiumBy.XPATH,
        '//android.widget.FrameLayout[@resource-id="android:id/content"]'
        '/android.widget.FrameLayout/android.widget.FrameLayout'
        '/android.view.View/android.view.View/android.view.View[2]'
        '/android.view.View/android.view.View[3]'
        '/android.widget.Button[6]',
    )
    RED_CARD_AFTER_FOUL_BUTTON = (
        AppiumBy.XPATH,
        '//android.widget.FrameLayout[@resource-id="android:id/content"]'
        '/android.widget.FrameLayout/android.widget.FrameLayout'
        '/android.view.View/android.view.View/android.view.View[2]'
        '/android.view.View/android.view.View[3]'
        '/android.widget.Button[12]',
    )
    OFFSIDE_PLUS_BUTTON = (
        AppiumBy.XPATH,
        '//android.widget.FrameLayout[@resource-id="android:id/content"]'
        '/android.widget.FrameLayout/android.widget.FrameLayout'
        '/android.view.View/android.view.View/android.view.View[2]'
        '/android.view.View/android.view.View[3]'
        '/android.widget.Button[8]',
    )
    YELLOW_CARD_PLUS_BUTTON = (
        AppiumBy.XPATH,
        '//android.widget.FrameLayout[@resource-id="android:id/content"]'
        '/android.widget.FrameLayout/android.widget.FrameLayout'
        '/android.view.View/android.view.View/android.view.View[2]'
        '/android.view.View/android.view.View[3]'
        '/android.widget.Button[10]',
    )
    RED_CARD_PLUS_BUTTON = YELLOW_CARD_PLUS_BUTTON

    def open_self_team_player_picker(self):
        wait_until(
            self.driver,
            EC.visibility_of_element_located(self.MATCH_CONFIRMATION),
        )
        window_size = self.driver.get_window_size()

        while True:
            try:
                wait_until(
                    self.driver,
                    EC.visibility_of_element_located(
                        self.SELECT_PLAYERS_BUTTON
                    ),
                )
                break
            except TimeoutException:
                wait_until(
                    self.driver,
                    EC.visibility_of_element_located(
                        self.MATCH_CONFIRMATION
                    ),
                )
                can_scroll_more = self.driver.execute_script(
                    "mobile: scrollGesture",
                    {
                        "left": int(window_size["width"] * 0.05),
                        "top": int(window_size["height"] * 0.15),
                        "width": int(window_size["width"] * 0.90),
                        "height": int(window_size["height"] * 0.70),
                        "direction": "down",
                        "percent": 0.65,
                    },
                )
                if any(
                    element.is_displayed()
                    for element in self.driver.find_elements(
                        *self.SELECT_PLAYERS_BUTTON
                    )
                ):
                    break
                if not can_scroll_more:
                    raise TimeoutException(
                        Texts.SELECT_PLAYERS_BUTTON_NOT_FOUND
                    )

        wait_until(
            self.driver,
            EC.visibility_of_element_located(self.MATCH_CONFIRMATION),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.SELECT_PLAYERS_BUTTON),
        ).click()

    def select_self_team_players(self):
        self._select_five_nonplaying_players(select_you_first=True)

    def confirm_self_lineup_and_open_opponent_player_picker(
        self,
        team_identifier,
    ):
        self._confirm_lineup_roles()
        team_lineup_locator = (
            AppiumBy.ACCESSIBILITY_ID,
            Texts.TEAM_LINEUP_ACCESSIBILITY.format(team_identifier),
        )
        wait_until(
            self.driver,
            lambda current_driver: self._find_team_lineup_tab_or_scroll(
                current_driver,
                team_lineup_locator,
            ),
            timeout=60,
        ).click()

        self._scroll_to_select_players_button()
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.SELECT_PLAYERS_BUTTON),
        ).click()

    def select_opponent_team_players_and_set_scorer(self):
        self._select_five_nonplaying_players()
        self._confirm_lineup_roles()
        wait_until(
            self.driver,
            EC.invisibility_of_element_located(self.CONFIRM_LINEUP_BUTTON),
        )

        window_size = self.driver.get_window_size()
        scroll_percent = 0.65
        scroll_area_height = int(window_size["height"] * 0.70)
        self.driver.execute_script(
            "mobile: scrollGesture",
            {
                "left": int(window_size["width"] * 0.05),
                "top": int(window_size["height"] * 0.15),
                "width": int(window_size["width"] * 0.90),
                "height": scroll_area_height,
                "direction": "up",
                "percent": scroll_percent,
                "speed": max(
                    1,
                    round(scroll_area_height * scroll_percent / 5),
                ),
            },
        )

        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.SCORER_BUTTON),
        ).click()
        self._select_available_player()
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.SET_SCORER_BUTTON),
        ).click()
        time.sleep(10)

    def complete_toss_setup(self, team_identifier):
        go_for_toss = wait_until(
            self.driver,
            EC.visibility_of_element_located(self.GO_FOR_TOSS_BUTTON),
        )
        if not go_for_toss.is_enabled():
            raise RuntimeError(Texts.GO_FOR_TOSS_DISABLED)
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.GO_FOR_TOSS_BUTTON),
        ).click()
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.FLIP_COIN_BUTTON),
        ).click()

        team_locator = self._toss_team_locator(team_identifier)
        wait_until(
            self.driver,
            EC.element_to_be_clickable(team_locator),
        ).click()
        self._scroll_until_visible_with_timeout(
            self.GOAL_POST_BUTTON,
            Texts.GOAL_POST,
            "up",
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.GOAL_POST_BUTTON),
        ).click()
        self._scroll_until_visible_with_timeout(
            self.START_PLAYING_BUTTON,
            Texts.START_PLAYING,
            "down",
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.START_PLAYING_BUTTON),
        ).click()

    def _toss_team_locator(self, team_identifier):
        team_accessibility_prefix = (
            team_identifier + Texts.TEAM_TOSS_ACCESSIBILITY_SUFFIX
        )
        return (
            AppiumBy.XPATH,
            "//*[@clickable='true' and "
            "contains(translate(@content-desc, "
            f"'{Texts.ASCII_UPPERCASE}', '{Texts.ASCII_LOWERCASE}'), "
            f"{self._xpath_literal(team_accessibility_prefix)})]",
        )

    def start_first_half(self):
        wait_until(
            self.driver,
            EC.element_to_be_clickable(
                self._match_clock_play_button_locator(
                    Texts.FIRST_HALF_NEXT
                )
            ),
        ).click()

    def play_first_half(self):
        selected_players = set()
        window_size = self.driver.get_window_size()

        self._select_another_match_player(selected_players, window_size)
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.FIRST_PLUS_ONE_BUTTON),
        ).click()

        self._select_another_match_player(selected_players, window_size)
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.FIRST_PLUS_ONE_BUTTON),
        ).click()

        self._select_another_match_player(selected_players, window_size)
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.FOUL_PLUS_BUTTON),
        ).click()

        self._select_another_match_player(selected_players, window_size)
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.RED_CARD_AFTER_FOUL_BUTTON),
        ).click()

        self._end_period(
            self.END_BUTTON,
            Texts.END_PERIOD_POPUP_NOT_VISIBLE,
        )
        time.sleep(30)

    def start_second_half(self, team_identifier):
        wait_until(
            self.driver,
            EC.element_to_be_clickable(
                self._match_clock_play_button_locator(
                    Texts.SECOND_HALF_NEXT
                )
            ),
        ).click()
        team_playing_locator = (
            AppiumBy.XPATH,
            "//android.view.View[@content-desc=%s]"
            % self._xpath_literal(
                Texts.TEAM_PLAYING_DESCRIPTION.format(team_identifier)
            ),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(team_playing_locator),
        ).click()

    def play_second_half(self):
        selected_players = set()
        window_size = self.driver.get_window_size()

        for locator in (
            self.OFFSIDE_PLUS_BUTTON,
            self.YELLOW_CARD_PLUS_BUTTON,
            self.RED_CARD_PLUS_BUTTON,
        ):
            self._select_another_match_player(selected_players, window_size)
            wait_until(
                self.driver,
                EC.element_to_be_clickable(locator),
            ).click()

        self._end_period(
            (
                AppiumBy.XPATH,
                '//android.widget.Button[@content-desc="%s"]' % Texts.END,
            ),
            Texts.END_PERIOD_CONFIRMATION_NOT_VISIBLE,
        )

    def finish_match_and_review_tabs(self, team_identifier):
        self._scroll_until_visible_with_timeout(
            self.FINISH_MATCH_BUTTON,
            Texts.FINISH_MATCH,
            "down",
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.FINISH_MATCH_BUTTON),
        ).click()
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.FINISH_MATCH_BUTTON),
        ).click()

        self._click_tab(self.INFO_TAB, Texts.INFO_TAB)
        self._slow_scroll_to_edge("down", Texts.INFO_LABEL)
        self._slow_scroll_to_edge("up", Texts.INFO_LABEL)

        self._click_tab(self.SUMMARY_TAB, Texts.SUMMARY_TAB)
        self._slow_scroll_to_edge("down", Texts.SUMMARY_LABEL)
        self._slow_scroll_to_edge("up", Texts.SUMMARY_LABEL)

        self._click_tab(self.SQUADS_TAB, Texts.SQUADS_TAB)
        self._slow_scroll_for("up", 5)
        self._slow_scroll_for("down", 2)

        opponent_team_locator = (
            AppiumBy.XPATH,
            "//android.view.View[@content-desc=%s]"
            % self._xpath_literal(
                Texts.TEAM_LINEUP_ACCESSIBILITY.format(team_identifier)
            ),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(opponent_team_locator),
        ).click()
        self._slow_scroll_for("down", 5)
        self._slow_scroll_for("up", 2)

        close_popup_matches = self.driver.find_elements(
            AppiumBy.ACCESSIBILITY_ID,
            Texts.CLOSE,
        )
        if close_popup_matches and close_popup_matches[0].is_displayed():
            close_popup_matches[0].click()
            time.sleep(1)

        self._click_logs_tab()
        self._slow_scroll_for("up", 5)
        self._slow_scroll_for("down", 2)

        self._click_tab(self.PHOTOS_TAB, Texts.PHOTOS_TAB)
        self._slow_scroll_for("up", 5)
        self._slow_scroll_for("down", 2)

        self._click_tab(self.SUMMARY_TAB, Texts.SUMMARY_TAB)
        like_icon_locator = (
            AppiumBy.XPATH,
            "//android.view.View[@content-desc=%s]"
            % self._xpath_literal(Texts.LIKE_COUNT),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(like_icon_locator),
        ).click()

    def _confirm_lineup_roles(self):
        wait_until(
            self.driver,
            EC.element_to_be_clickable(
                self.PLAYER_SELECTION_CONTINUE_BUTTON
            ),
        ).click()
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.SKIP_CHOOSE_CAPTAIN_BUTTON),
        ).click()
        captain_locator = (
            AppiumBy.XPATH,
            "(//android.widget.Button[@content-desc=%s])[1]"
            % self._xpath_literal(Texts.CAPTAIN_OPTION),
        )
        goalkeeper_locator = (
            AppiumBy.XPATH,
            "(//android.widget.Button[@content-desc=%s])[2]"
            % self._xpath_literal(Texts.GOALKEEPER_OPTION),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(captain_locator),
        ).click()
        wait_until(
            self.driver,
            EC.element_to_be_clickable(goalkeeper_locator),
        ).click()
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.CONFIRM_LINEUP_BUTTON),
        ).click()

    def _find_team_lineup_tab_or_scroll(self, driver, locator):
        try:
            team_lineup_tab = driver.find_element(*locator)
            if team_lineup_tab.is_displayed() and team_lineup_tab.is_enabled():
                return team_lineup_tab
        except (NoSuchElementException, StaleElementReferenceException):
            pass
        self._scroll_team_lineup_section(driver)
        return False

    def _scroll_team_lineup_section(self, driver):
        window_size = driver.get_window_size()
        driver.execute_script(
            "mobile: scrollGesture",
            {
                "left": int(window_size["width"] * 0.05),
                "top": int(window_size["height"] * 0.15),
                "width": int(window_size["width"] * 0.90),
                "height": int(window_size["height"] * 0.70),
                "direction": "down",
                "percent": 0.35,
            },
        )
        return False

    def _scroll_to_select_players_button(self):
        window_size = self.driver.get_window_size()
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            if any(
                element.is_displayed()
                for element in self.driver.find_elements(
                    *self.SELECT_PLAYERS_BUTTON
                )
            ):
                return
            can_scroll_more = self.driver.execute_script(
                "mobile: scrollGesture",
                {
                    "left": int(window_size["width"] * 0.05),
                    "top": int(window_size["height"] * 0.15),
                    "width": int(window_size["width"] * 0.90),
                    "height": int(window_size["height"] * 0.70),
                    "direction": "down",
                    "percent": 0.65,
                },
            )
            if any(
                element.is_displayed()
                for element in self.driver.find_elements(
                    *self.SELECT_PLAYERS_BUTTON
                )
            ):
                return
            if not can_scroll_more:
                raise TimeoutException(
                    Texts.SELECT_PLAYERS_BUTTON_NOT_FOUND
                )
        raise TimeoutException(Texts.SELECT_PLAYERS_BUTTON_NOT_VISIBLE)

    def _select_five_nonplaying_players(self, select_you_first=False):
        picker_locator = (
            AppiumBy.XPATH,
            self.PLAYER_PICKER[1]
            % (
                self._xpath_literal(Texts.SELECT_PLAYERS),
                self._xpath_literal(Texts.PLAYER_COUNT_SEPARATOR),
            ),
        )

        def selected_count():
            description = self.driver.find_element(
                *picker_locator
            ).get_attribute("contentDescription") or ""
            for line in description.splitlines():
                if Texts.PLAYER_COUNT_SEPARATOR in line:
                    try:
                        return int(line.split("/", 1)[0].strip())
                    except ValueError as error:
                        raise RuntimeError(
                            Texts.PLAYER_PICKER_COUNT_INVALID
                        ) from error
            raise RuntimeError(Texts.PLAYER_PICKER_COUNT_NOT_FOUND)

        wait_until(
            self.driver,
            EC.presence_of_element_located(picker_locator),
        )
        if selected_count() != 0:
            raise RuntimeError(Texts.PLAYER_PICKER_MUST_START_EMPTY)

        self._scroll_player_list_to_top()
        selected_players = set()
        if select_you_first:
            you_player_key = self._select_player_marked_you()
            wait_until(
                self.driver,
                lambda _: selected_count() == 1,
            )
            selected_players.add(you_player_key)
            self._scroll_player_list_to_top()

        deadline = time.monotonic() + 180
        while time.monotonic() < deadline and selected_count() < 5:
            player_to_select = None
            for player in self.driver.find_elements(*self.PLAYER_ROWS):
                description = self._player_description(player)
                if not description:
                    continue
                if (
                    self._is_player_playing(description)
                    or Texts.ADD_PLAYER in description.casefold()
                    or self._player_key(description) in selected_players
                    or player.get_attribute("selected") == "true"
                    or not player.is_displayed()
                    or not player.is_enabled()
                ):
                    continue
                player_to_select = (player, self._player_key(description))
                break

            if player_to_select is None:
                scroll_view = wait_until(
                    self.driver,
                    EC.presence_of_element_located(
                        (
                            AppiumBy.XPATH,
                            "//android.widget.ScrollView[@scrollable='true']",
                        )
                    ),
                )
                if not self._scroll_player_list(scroll_view, "down"):
                    raise RuntimeError(Texts.NOT_ENOUGH_ELIGIBLE_PLAYERS)
                continue

            player, key = player_to_select
            previous_count = selected_count()
            for attempt in range(2):
                player.click()
                try:
                    wait_until(
                        self.driver,
                        lambda _: (
                            selected_count() == previous_count + 1
                            or player.get_attribute("selected") == "true"
                        ),
                    )
                    break
                except TimeoutException:
                    if attempt == 1:
                        raise RuntimeError(
                            Texts.PLAYER_SELECTION_NOT_UPDATED.format(
                                key,
                                previous_count,
                                selected_count(),
                            )
                        )
            selected_players.add(key)

        if selected_count() != 5:
            raise RuntimeError(Texts.EXACTLY_FIVE_PLAYERS_REQUIRED)

    def _scroll_player_list_to_top(self):
        scroll_deadline = time.monotonic() + 60
        scroll_view_locator = (
            AppiumBy.XPATH,
            "//android.widget.ScrollView[@scrollable='true']",
        )
        while time.monotonic() < scroll_deadline:
            scroll_view = wait_until(
                self.driver,
                EC.presence_of_element_located(scroll_view_locator),
            )
            if not self._scroll_player_list(scroll_view, "up"):
                return
        raise RuntimeError(Texts.PLAYER_LIST_NOT_AT_TOP)

    def _select_player_marked_you(self, exclude_playing=False):
        user_description_locator = (
            AppiumBy.XPATH,
            "//*[@clickable='true' and ("
            "contains(translate(@content-desc, "
            f"'{Texts.ASCII_UPPERCASE}', '{Texts.ASCII_LOWERCASE}'), "
            f"{self._xpath_literal(Texts.PLAYER_MARKED_YOU.casefold())}) "
            "or contains(translate(@text, "
            f"'{Texts.ASCII_UPPERCASE}', '{Texts.ASCII_LOWERCASE}'), "
            f"{self._xpath_literal(Texts.PLAYER_MARKED_YOU.casefold())}))]",
        )
        user_label_locator = (
            AppiumBy.XPATH,
            "//*[contains(translate(normalize-space(@text), "
            f"'{Texts.ASCII_UPPERCASE}', '{Texts.ASCII_LOWERCASE}'), "
            f"{self._xpath_literal(Texts.PLAYER_MARKED_YOU.casefold())}) "
            "or contains(translate(normalize-space(@content-desc), "
            f"'{Texts.ASCII_UPPERCASE}', '{Texts.ASCII_LOWERCASE}'), "
            f"{self._xpath_literal(Texts.PLAYER_MARKED_YOU.casefold())})]",
        )
        ancestor_locator = (
            AppiumBy.XPATH,
            "ancestor::*[@clickable='true'][1]",
        )
        deadline = time.monotonic() + 60

        while time.monotonic() < deadline:
            for player in self.driver.find_elements(*user_description_locator):
                description = self._player_description(player)
                if (
                    re.search(
                        r"\byou\b",
                        description,
                        re.IGNORECASE,
                    )
                    and not (
                        exclude_playing
                        and Texts.PLAYING_LABEL in description.casefold()
                    )
                    and player.is_displayed()
                    and player.is_enabled()
                ):
                    player.click()
                    return self._player_key(description)

            for label in self.driver.find_elements(*user_label_locator):
                label_description = self._player_description(label)
                if not re.search(
                    r"\byou\b",
                    label_description,
                    re.IGNORECASE,
                ):
                    continue
                for player in label.find_elements(*ancestor_locator):
                    description = (
                        self._player_description(player) or label_description
                    )
                    if (
                        not (
                            exclude_playing
                            and Texts.PLAYING_LABEL
                            in description.casefold()
                        )
                        and player.is_displayed()
                        and player.is_enabled()
                    ):
                        player.click()
                        return self._player_key(description)

            scroll_view = wait_until(
                self.driver,
                EC.presence_of_element_located(
                    (
                        AppiumBy.XPATH,
                        "//android.widget.ScrollView[@scrollable='true']",
                    )
                ),
            )
            if not self._scroll_player_list(scroll_view, "down"):
                break

        raise RuntimeError(Texts.PLAYER_MARKED_YOU_NOT_FOUND)

    def _select_available_player(self, exclude_playing=False):
        user_description_locator = (
            AppiumBy.XPATH,
            "//*[@clickable='true' and contains(@content-desc, %s)]"
            % self._xpath_literal(Texts.PLAYER_MARKED_YOU),
        )
        user_label_locator = (
            AppiumBy.XPATH,
            "//*[normalize-space(@text)=%s "
            "or normalize-space(@content-desc)=%s]"
            "/ancestor::*[@clickable='true' "
            "and (@class='android.widget.ImageView' "
            "or @class='android.view.View')][1]"
            % (
                self._xpath_literal(Texts.PLAYER_MARKED_YOU),
                self._xpath_literal(Texts.PLAYER_MARKED_YOU),
            ),
        )
        deadline = time.monotonic() + 60

        while time.monotonic() < deadline:
            player_rows = self.driver.find_elements(*self.PLAYER_ROWS)
            candidates = self.driver.find_elements(*user_description_locator)
            candidates.extend(
                self.driver.find_elements(*user_label_locator)
            )
            for player in candidates:
                description = self._player_description(player)
                if (
                    any(
                        line.strip().casefold()
                        == Texts.PLAYER_MARKED_YOU.casefold()
                        for line in description.splitlines()
                    )
                    and not (
                        exclude_playing
                        and Texts.PLAYING_LABEL in description.casefold()
                    )
                    and player.is_displayed()
                    and player.is_enabled()
                ):
                    player.click()
                    return self._player_key(description)

            for player in player_rows:
                description = self._player_description(player)
                if (
                    description
                    and Texts.ADD_PLAYER not in description.casefold()
                    and not (
                        exclude_playing
                        and self._is_player_playing(description)
                    )
                    and player.is_displayed()
                    and player.is_enabled()
                ):
                    player.click()
                    return self._player_key(description)

            scroll_view = wait_until(
                self.driver,
                EC.presence_of_element_located(
                    (
                        AppiumBy.XPATH,
                        "//android.widget.ScrollView[@scrollable='true']",
                    )
                ),
            )
            if not self._scroll_player_list(scroll_view, "down"):
                break

        raise RuntimeError(Texts.PLAYER_NOT_FOUND)

    def _select_another_match_player(self, selected_players, window_size):
        player_locator = (
            AppiumBy.XPATH,
            "//android.widget.ImageView[@clickable='true' "
            "and normalize-space(@content-desc)!='']",
        )
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            for player in self.driver.find_elements(*player_locator):
                description = self._player_description(player)
                if not description:
                    continue
                player_key = self._player_key(description)
                bounds = player.rect
                if (
                    player.is_displayed()
                    and player.is_enabled()
                    and bounds["y"] >= int(window_size["height"] * 0.15)
                    and bounds["y"] + bounds["height"]
                    <= int(window_size["height"] * 0.92)
                    and player_key not in selected_players
                ):
                    player.click()
                    selected_players.add(player_key)
                    return

            self.driver.execute_script(
                "mobile: scrollGesture",
                {
                    "left": int(window_size["width"] * 0.08),
                    "top": int(window_size["height"] * 0.58),
                    "width": int(window_size["width"] * 0.84),
                    "height": int(window_size["height"] * 0.34),
                    "direction": "down",
                    "percent": 0.65,
                },
            )

        raise RuntimeError(Texts.NO_VISIBLE_MATCH_PLAYER)

    def _end_period(self, end_button_locator, error_message):
        self._scroll_until_visible_with_timeout(
            end_button_locator,
            Texts.END,
            "up",
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(end_button_locator),
        ).click()
        for locator in self._end_period_confirmation_locators():
            try:
                confirmation = wait_until(
                    self.driver,
                    EC.element_to_be_clickable(locator),
                    timeout=10,
                )
                confirmation.click()
                return
            except TimeoutException:
                continue
        raise TimeoutException(error_message)

    def _end_period_confirmation_locators(self):
        return (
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

    def _click_logs_tab(self):
        logs_tab_locator = (
            AppiumBy.XPATH,
            self.LOGS_TAB[1] % self._xpath_literal(Texts.LOGS_TAB),
        )
        logs_fallback_locator = (
            AppiumBy.XPATH,
            "//*[@clickable='true' and "
            "contains(normalize-space(@content-desc), %s)]"
            % self._xpath_literal(Texts.LOGS_LABEL),
        )
        for _ in range(8):
            for locator in (logs_tab_locator, logs_fallback_locator):
                for element in self.driver.find_elements(*locator):
                    if element.is_displayed():
                        element.click()
                        return
            horizontal_scroll_views = self.driver.find_elements(
                AppiumBy.CLASS_NAME,
                "android.widget.HorizontalScrollView",
            )
            if horizontal_scroll_views:
                self.driver.execute_script(
                    "mobile: scrollGesture",
                    {
                        "elementId": horizontal_scroll_views[0].id,
                        "direction": "right",
                        "percent": 0.65,
                        "speed": 300,
                    },
                )
                time.sleep(0.25)
        raise TimeoutException(Texts.LOGS_TAB_NOT_VISIBLE)

    def _click_tab(self, locator_template, description):
        locator = (
            AppiumBy.XPATH,
            locator_template[1] % self._xpath_literal(description),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(locator),
        ).click()

    def _match_clock_play_button_locator(self, next_text):
        return (
            AppiumBy.XPATH,
            "//android.view.View[contains(@content-desc, %s) "
            "and contains(@content-desc, %s) "
            "and contains(@content-desc, %s)]"
            "/android.widget.Button[1]"
            % (
                self._xpath_literal(Texts.MATCH_CLOCK),
                self._xpath_literal(Texts.MATCH_NOT_STARTED),
                self._xpath_literal(next_text),
            ),
        )

    def _scroll_player_list(self, scroll_view, direction):
        before = self.driver.page_source
        self.driver.execute_script(
            "mobile: scrollGesture",
            {
                "elementId": scroll_view.id,
                "direction": direction,
                "percent": 0.65,
            },
        )
        return self.driver.page_source != before

    def _scroll_until_visible_with_timeout(
        self,
        locator,
        element_name,
        direction,
        timeout=60,
    ):
        window_size = self.driver.get_window_size()
        deadline = time.monotonic() + timeout
        scroll_view_locator = (
            AppiumBy.XPATH,
            "//android.widget.ScrollView[@scrollable='true']",
        )
        while time.monotonic() < deadline:
            if any(
                element.is_displayed()
                for element in self.driver.find_elements(*locator)
            ):
                return
            scroll_views = self.driver.find_elements(*scroll_view_locator)
            if scroll_views:
                before_scroll = self.driver.page_source
                self.driver.execute_script(
                    "mobile: scrollGesture",
                    {
                        "elementId": scroll_views[0].id,
                        "direction": direction,
                        "percent": 0.85,
                        "speed": 300,
                    },
                )
                if before_scroll == self.driver.page_source:
                    time.sleep(0.5)
            else:
                self.driver.execute_script(
                    "mobile: scrollGesture",
                    {
                        "left": int(window_size["width"] * 0.05),
                        "top": int(window_size["height"] * 0.15),
                        "width": int(window_size["width"] * 0.90),
                        "height": int(window_size["height"] * 0.70),
                        "direction": direction,
                        "percent": 0.85,
                        "speed": 300,
                    },
                )
            if any(
                element.is_displayed()
                for element in self.driver.find_elements(*locator)
            ):
                return
        raise TimeoutException(
            Texts.ELEMENT_NOT_VISIBLE.format(element_name, direction)
        )

    def _slow_scroll_to_edge(self, direction, page_name, timeout=120):
        window_size = self.driver.get_window_size()
        deadline = time.monotonic() + timeout
        scroll_view_locator = (
            AppiumBy.XPATH,
            "//android.widget.ScrollView[@scrollable='true']",
        )
        while time.monotonic() < deadline:
            scroll_views = self.driver.find_elements(*scroll_view_locator)
            if scroll_views:
                gesture = {
                    "elementId": scroll_views[0].id,
                    "direction": direction,
                    "percent": 0.25,
                    "speed": 300,
                }
            else:
                gesture = {
                    "left": int(window_size["width"] * 0.05),
                    "top": int(window_size["height"] * 0.20),
                    "width": int(window_size["width"] * 0.90),
                    "height": int(window_size["height"] * 0.65),
                    "direction": direction,
                    "percent": 0.25,
                    "speed": 300,
                }
            if not self.driver.execute_script(
                "mobile: scrollGesture",
                gesture,
            ):
                return
        edge = "bottom" if direction == "down" else "top"
        raise TimeoutException(
            Texts.SCROLL_EDGE_NOT_REACHED.format(page_name, edge)
        )

    def _slow_scroll_for(self, direction, seconds):
        window_size = self.driver.get_window_size()
        scroll_view_locator = (
            AppiumBy.XPATH,
            "//android.widget.ScrollView[@scrollable='true']",
        )
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            scroll_views = self.driver.find_elements(*scroll_view_locator)
            if scroll_views:
                gesture = {
                    "elementId": scroll_views[0].id,
                    "direction": direction,
                    "percent": 0.20,
                    "speed": 300,
                }
            else:
                gesture = {
                    "left": int(window_size["width"] * 0.05),
                    "top": int(window_size["height"] * 0.20),
                    "width": int(window_size["width"] * 0.90),
                    "height": int(window_size["height"] * 0.65),
                    "direction": direction,
                    "percent": 0.20,
                    "speed": 300,
                }
            self.driver.execute_script("mobile: scrollGesture", gesture)
            time.sleep(0.25)

    @staticmethod
    def _player_description(player):
        description = player.get_attribute("contentDescription") or ""
        text = player.get_attribute("text") or ""
        return "\n".join(value for value in (description, text) if value)

    @staticmethod
    def _player_key(description):
        return description.splitlines()[0].strip()

    @staticmethod
    def _is_player_playing(description):
        return any(
            Texts.PLAYING_LABEL.split()[-1] in line.casefold()
            for line in description.splitlines()
        )
