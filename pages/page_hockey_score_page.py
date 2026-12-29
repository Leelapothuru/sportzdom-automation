import time

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC

from pages.page_football_score_page import FootballScorePage
from utils.hockey_score_texts import HockeyScoreTexts as Texts
from utils.waits import wait_until


class HockeyScorePage(FootballScorePage):
    HOCKEY_CARD = (
        AppiumBy.XPATH,
        '//android.widget.ImageView[@content-desc="%s"]' % Texts.HOCKEY,
    )
    FOOTBALL_CARD = HOCKEY_CARD
    GREEN_CARD_PLUS_BUTTON = (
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

    def run_full_match_flow(
        self,
        opponent_team_search,
        opponent_team_identifier,
        match_duration_minutes,
        venue_search,
        venue_expected_location,
    ):
        self.activate_app()
        self.open_play_now_flow()
        self.select_gender()

        own_team = self.select_team(Texts.YOUR_SIDE)
        assert own_team, Texts.TEAM_SELECTION_FAILED

        opponent_team = self.select_team(
            Texts.OPPONENT,
            search_term=opponent_team_search,
            team_identifier=opponent_team_identifier,
        )
        assert opponent_team_identifier in opponent_team.casefold(), (
            Texts.TEAM_SELECTION_FAILED
        )

        self.select_player_format()
        duration = self.set_duration(match_duration_minutes)
        assert duration == match_duration_minutes, Texts.DURATION_NOT_ACCEPTED

        venue = self.select_venue(venue_search, venue_expected_location)
        assert venue_expected_location.casefold() in venue.casefold(), (
            Texts.VENUE_NOT_SELECTED
        )

        assert self.submit_match(), Texts.MATCH_CONFIRMATION_NOT_DISMISSED
        wait_until(
            self.driver,
            EC.visibility_of_element_located(self.MATCH_CONFIRMATION),
        )

        self.open_self_team_player_picker()
        self.select_self_team_players()
        self.confirm_self_lineup_and_open_opponent_player_picker(
            opponent_team_identifier
        )
        self.select_opponent_team_players_and_set_scorer()
        self.complete_toss_setup(opponent_team_identifier)
        self.start_first_quarter()
        self.play_first_quarter()
        self.start_second_quarter(opponent_team_identifier)
        self.play_remaining_quarters(opponent_team_identifier)
        self.finish_match_and_review_tabs(opponent_team_identifier)

    def open_play_now_flow(self):
        self._ensure_home_ready()
        deadline = time.monotonic() + max(self.timeout, 15)
        gender_locator = (
            AppiumBy.ACCESSIBILITY_ID,
            Texts.GENDER,
        )

        while time.monotonic() < deadline:
            if self.driver.find_elements(*gender_locator):
                return

            select_whom_cards = self.driver.find_elements(
                AppiumBy.XPATH,
                "//*[@clickable='true' and starts-with(@content-desc, %s)]"
                % self._xpath_literal(Texts.MYSELF_PREFIX),
            )
            if select_whom_cards:
                select_whom_cards[0].click()
                time.sleep(1)
                play_now_cards = self.driver.find_elements(
                    AppiumBy.XPATH,
                    "//*[@clickable='true' and starts-with(@content-desc, %s)]"
                    % self._xpath_literal(Texts.PLAY_NOW_PREFIX),
                )
                if play_now_cards:
                    play_now_cards[0].click()
                    wait_until(
                        self.driver,
                        EC.element_to_be_clickable(self.CONTINUE_BUTTON),
                        15,
                    ).click()
                    wait_until(
                        self.driver,
                        EC.element_to_be_clickable(gender_locator),
                        15,
                    )
                    return
                continue

            if self.driver.find_elements(*self.CONTINUE_BUTTON):
                wait_until(
                    self.driver,
                    EC.element_to_be_clickable(self.CONTINUE_BUTTON),
                ).click()
                wait_until(
                    self.driver,
                    EC.element_to_be_clickable(gender_locator),
                    15,
                )
                return

            if self.driver.find_elements(*self.MYSELF_CARD):
                wait_until(
                    self.driver,
                    EC.element_to_be_clickable(self.MYSELF_CARD),
                ).click()
                continue

            if self.driver.find_elements(*self.PLAY_NOW_CARD):
                wait_until(
                    self.driver,
                    EC.element_to_be_clickable(self.PLAY_NOW_CARD),
                ).click()
                continue

            if self.driver.find_elements(*self.START_MATCH_BUTTON):
                wait_until(
                    self.driver,
                    EC.element_to_be_clickable(self.START_MATCH_BUTTON),
                ).click()
                continue

            if self.driver.find_elements(*self.HOCKEY_CARD):
                wait_until(
                    self.driver,
                    EC.element_to_be_clickable(self.HOCKEY_CARD),
                ).click()
                continue

            if self.driver.find_elements(*self.PLAY_BUTTON):
                wait_until(
                    self.driver,
                    EC.element_to_be_clickable(self.PLAY_BUTTON),
                ).click()
                search_fields = self.driver.find_elements(
                    AppiumBy.CLASS_NAME,
                    "android.widget.EditText",
                )
                if search_fields:
                    search_fields[0].click()
                    search_fields[0].send_keys(Texts.HOCKEY)
                continue

            time.sleep(0.5)

        with open(
            Texts.HOCKEY_OPEN_PLAY_TIMEOUT_PATH,
            "w",
            encoding="utf-8",
        ) as source_file:
            source_file.write(self.driver.page_source)
        raise TimeoutException(
            Texts.HOCKEY_OPEN_PLAY_TIMEOUT.format(
                Texts.HOCKEY_OPEN_PLAY_TIMEOUT_PATH
            )
        )

    def _scroll_down_until_football_found(self):
        deadline = time.monotonic() + self.timeout
        search_fields = self.driver.find_elements(
            AppiumBy.CLASS_NAME,
            "android.widget.EditText",
        )
        if not search_fields:
            raise TimeoutException(Texts.HOCKEY_SEARCH_FIELD_NOT_FOUND)

        search_field = search_fields[0]
        search_field.click()
        search_field.send_keys(Texts.HOCKEY)

        while time.monotonic() < deadline:
            if self.driver.find_elements(*self.HOCKEY_CARD):
                return
            time.sleep(0.25)

        raise TimeoutException(Texts.HOCKEY_OPTION_NOT_FOUND)

    def _opponent_team_locator(self, team_identifier):
        identifier = self._xpath_literal(team_identifier.casefold())
        team_type = self._xpath_literal(Texts.TEAM_ACCESSIBILITY_SUFFIX)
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

    def _toss_team_locator(self, team_identifier):
        return (
            AppiumBy.XPATH,
            "//android.view.View[@content-desc=%s]"
            % self._xpath_literal(
                Texts.TOSS_TEAM_CONTENT_DESCRIPTION.format(team_identifier)
            ),
        )

    def confirm_self_lineup_and_open_opponent_player_picker(
        self,
        opponent_team_identifier,
    ):
        self._confirm_lineup_roles()
        team_lineup_locator = (
            AppiumBy.XPATH,
            "//*[@clickable='true' "
            "and contains(translate(normalize-space(@content-desc), "
            f"'{Texts.ASCII_UPPERCASE}', '{Texts.ASCII_LOWERCASE}'), "
            f"{self._xpath_literal(opponent_team_identifier.casefold())}) "
            "and contains(translate(normalize-space(@content-desc), "
            f"'{Texts.ASCII_UPPERCASE}', '{Texts.ASCII_LOWERCASE}'), "
            f"{self._xpath_literal(Texts.TEAM_ACCESSIBILITY_SUFFIX)})]",
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(team_lineup_locator),
        ).click()
        self._scroll_to_select_players_button()
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.SELECT_PLAYERS_BUTTON),
        ).click()

    def start_first_quarter(self):
        wait_until(
            self.driver,
            EC.element_to_be_clickable(
                self._match_clock_play_button_locator(
                    Texts.FIRST_QUARTER_NEXT
                )
            ),
        ).click()

    def play_first_quarter(self):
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
            EC.element_to_be_clickable(
                self.RED_CARD_AFTER_FOUL_BUTTON
            ),
        ).click()

        self._end_period(
            self.END_BUTTON,
            Texts.END_PERIOD_POPUP_NOT_VISIBLE,
        )

    def start_second_quarter(self, team_identifier):
        wait_until(
            self.driver,
            EC.element_to_be_clickable(
                self._match_clock_play_button_locator(
                    Texts.SECOND_QUARTER_NEXT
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

    def play_remaining_quarters(self, opponent_team_identifier):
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
            EC.element_to_be_clickable(self.GREEN_CARD_PLUS_BUTTON),
        ).click()

        self._select_another_match_player(selected_players, window_size)
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.YELLOW_CARD_PLUS_BUTTON),
        ).click()

        self._end_period(
            self.END_BUTTON,
            Texts.END_PERIOD_CONFIRMATION_NOT_VISIBLE,
        )
        self._start_quarter(Texts.THIRD_QUARTER_NEXT)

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

        self._end_period(
            self.END_BUTTON,
            Texts.END_PERIOD_CONFIRMATION_NOT_VISIBLE,
        )
        self._start_quarter(Texts.FOURTH_QUARTER_NEXT)
        time.sleep(15)

        self._select_self_team_tab(opponent_team_identifier)
        self._end_period(
            self.END_BUTTON,
            Texts.END_PERIOD_CONFIRMATION_NOT_VISIBLE,
        )

    def _start_quarter(self, next_text):
        wait_until(
            self.driver,
            EC.element_to_be_clickable(
                self._match_clock_play_button_locator(next_text)
            ),
        ).click()

    def _end_period(self, end_button_locator, error_message):
        super()._end_period(end_button_locator, error_message)
        wait_until(
            self.driver,
            EC.invisibility_of_element_located(
                (AppiumBy.ACCESSIBILITY_ID, Texts.END_PERIOD)
            ),
        )

    def _select_self_team_tab(self, opponent_team_identifier):
        opponent_team_tab = wait_until(
            self.driver,
            EC.visibility_of_element_located(
                (
                    AppiumBy.XPATH,
                    "//android.view.View[@content-desc=%s]"
                    % self._xpath_literal(
                        Texts.TEAM_PLAYING_DESCRIPTION.format(
                            opponent_team_identifier
                        )
                    ),
                )
            ),
        )

        known_self_team = self.driver.find_elements(
            AppiumBy.XPATH,
            "//android.view.View[@content-desc=%s]"
            % self._xpath_literal(Texts.KNOWN_SELF_TEAM),
        )
        if known_self_team and known_self_team[0].is_displayed():
            known_self_team[0].click()
            return

        team_tab_locator = (
            AppiumBy.XPATH,
            "//*[@clickable='true' and contains(@content-desc, %s)]"
            % self._xpath_literal(Texts.TEAM_PLAYING),
        )
        opponent_rect = opponent_team_tab.rect
        opponent_center_y = opponent_rect["y"] + opponent_rect["height"] / 2
        opponent_center_x = opponent_rect["x"] + opponent_rect["width"] / 2
        adjacent_candidates = []

        for candidate in self.driver.find_elements(*team_tab_locator):
            description = candidate.get_attribute("contentDescription") or ""
            candidate_rect = candidate.rect
            candidate_center_y = (
                candidate_rect["y"] + candidate_rect["height"] / 2
            )
            if (
                candidate.id != opponent_team_tab.id
                and candidate.is_displayed()
                and candidate.is_enabled()
                and Texts.TEAM_PLAYING in description.casefold()
                and abs(candidate_center_y - opponent_center_y)
                <= max(candidate_rect["height"], opponent_rect["height"])
            ):
                candidate_center_x = (
                    candidate_rect["x"] + candidate_rect["width"] / 2
                )
                adjacent_candidates.append(
                    (abs(candidate_center_x - opponent_center_x), candidate)
                )

        if not adjacent_candidates:
            raise TimeoutException(
                Texts.SELF_TEAM_TAB_NOT_FOUND.format(
                    opponent_team_identifier
                )
            )
        min(adjacent_candidates, key=lambda item: item[0])[1].click()

    def finish_match_and_review_tabs(self, opponent_team_identifier):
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

        opponent_team_element = self._find_opponent_team_element(
            opponent_team_identifier
        )
        opponent_team_element.click()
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

    def _find_opponent_team_element(self, opponent_team_identifier):
        exact_locator = (
            AppiumBy.XPATH,
            "//android.view.View[@content-desc=%s]"
            % self._xpath_literal(
                Texts.TEAM_PLAYING_DESCRIPTION.format(
                    opponent_team_identifier
                )
            ),
        )
        fallback_locator = (
            AppiumBy.XPATH,
            "//*[@clickable='true' and "
            "contains(translate(normalize-space(@content-desc), "
            f"'{Texts.ASCII_UPPERCASE}', '{Texts.ASCII_LOWERCASE}'), "
            f"{self._xpath_literal(Texts.OPPONENT_TEAM_USER_PREFIX.format(opponent_team_identifier))}) "
            "and contains(translate(normalize-space(@content-desc), "
            f"'{Texts.ASCII_UPPERCASE}', '{Texts.ASCII_LOWERCASE}'), "
            f"{self._xpath_literal(Texts.TEAM_ACCESSIBILITY_SUFFIX)})]",
        )

        for locator in (exact_locator, fallback_locator):
            for element in self.driver.find_elements(*locator):
                if element.is_displayed():
                    return element

        raise TimeoutException(
            Texts.OPPONENT_TEAM_NOT_VISIBLE.format(opponent_team_identifier)
        )
