import time

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC

from pages.football_play_page import FootballPlayPage
from pages.page_football_score_page import FootballScorePage
from utils.tug_of_war_texts import TugOfWarTexts as Texts
from utils.waits import wait_until


class TugOfWarPlayPage(FootballPlayPage):
    THREE_PLAYERS = (AppiumBy.ACCESSIBILITY_ID, Texts.THREE_PLAYERS)
    MATCH_SETUP = (
        AppiumBy.XPATH,
        "//android.view.View[contains(@content-desc, '%s')]"
        % Texts.MATCH_SETUP,
    )
    TUG_OF_WAR_CARD = (
        AppiumBy.XPATH,
        "//android.widget.ImageView[translate(@content-desc, '%s', '%s')='tug of war']"
        % (Texts.ASCII_UPPERCASE, Texts.ASCII_LOWERCASE),
    )
    FOOTBALL_CARD = TUG_OF_WAR_CARD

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

    def _return_to_match_setup(self):
        if self.driver.is_keyboard_shown():
            self.driver.hide_keyboard()
        for _ in range(2):
            if self.driver.find_elements(*self.MATCH_SETUP):
                return
            self.driver.back()
            try:
                wait_until(
                    self.driver,
                    EC.presence_of_element_located(self.MATCH_SETUP),
                    min(self.timeout, 3),
                )
                return
            except TimeoutException:
                continue
        raise RuntimeError(Texts.TEAM_SETUP_NOT_REOPENED)

    def _scroll_until_visible(self, locator, direction, description):
        if locator == self.VENUE_SECTION:
            direction = "down"
        return super()._scroll_until_visible(locator, direction, description)


class TugOfWarScorePage(FootballScorePage):
    PLAYER_COUNT_SEPARATOR = "/ 3"
    FINISH_MATCH_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        Texts.FINISH_MATCH,
    )
    OPPONENT_TEAM_LINEUP_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        Texts.OPPONENT_TEAM_LINEUP_TAB,
    )
    GOAL_POST_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        Texts.LEFT_END,
    )
    END_PULL_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        Texts.END_PULL,
    )

    def _confirm_lineup_roles(self):
        wait_until(
            self.driver,
            EC.element_to_be_clickable(
                self.PLAYER_SELECTION_CONTINUE_BUTTON
            ),
        ).click()

        skip_captain_locator = (
            AppiumBy.ACCESSIBILITY_ID,
            Texts.SKIP_CHOOSE_CAPTAIN,
        )
        if self.driver.find_elements(*skip_captain_locator):
            wait_until(
                self.driver,
                EC.element_to_be_clickable(skip_captain_locator),
            ).click()

        captain_label = self._xpath_literal(Texts.CAPTAIN_OPTION)
        captain_locator = (
            AppiumBy.XPATH,
            "(//android.widget.Button[@content-desc=%s])[1]"
            % captain_label,
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(captain_locator),
        ).click()
        try:
            wait_until(
                self.driver,
                lambda driver: (
                    driver.find_element(*captain_locator).get_attribute(
                        "selected"
                    )
                    == "true"
                ),
            )
        except TimeoutException as error:
            raise RuntimeError(
                Texts.CAPTAIN_SELECTION_NOT_CONFIRMED
            ) from error

        wait_until(
            self.driver,
            EC.visibility_of_element_located(self.CONFIRM_LINEUP_BUTTON),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.CONFIRM_LINEUP_BUTTON),
        ).click()
        wait_until(
            self.driver,
            EC.invisibility_of_element_located(self.CONFIRM_LINEUP_BUTTON),
        )

    def confirm_self_lineup_and_open_opponent_player_picker(
        self,
        team_identifier,
    ):
        self._confirm_lineup_roles()
        wait_until(
            self.driver,
            lambda current_driver: self._find_team_lineup_tab_or_scroll(
                current_driver,
                self.OPPONENT_TEAM_LINEUP_TAB,
            ),
            timeout=60,
        ).click()

        self._scroll_to_select_players_button()
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.SELECT_PLAYERS_BUTTON),
        ).click()

    def _scroll_player_list_to_top(self):
        return None

    def _toss_team_locator(self, team_identifier):
        return (
            AppiumBy.XPATH,
            Texts.TOSS_TEAM_XPATH_TEMPLATE,
        )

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

        wait_until(
            self.driver,
            EC.element_to_be_clickable(
                self._toss_team_locator(team_identifier)
            ),
        ).click()
        self._scroll_until_visible_with_timeout(
            self.GOAL_POST_BUTTON,
            Texts.LEFT_END,
            "down",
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
        print("Tug of War: Start Playing button clicked.")

    def start_live_pull_flow(self):
        print("Tug of War: Waiting 5 seconds after Start Playing.")
        time.sleep(5)

        start_pull_locator = (
            AppiumBy.ACCESSIBILITY_ID,
            Texts.START_PULL_ONE,
        )
        print("Tug of War: Waiting for Start pull 1.")
        wait_until(
            self.driver,
            EC.element_to_be_clickable(start_pull_locator),
        ).click()
        print("Tug of War: Start pull 1 button clicked.")

        print("Tug of War: Waiting 5 seconds after Start pull 1.")
        time.sleep(5)

        first_won_pull_locator = (
            AppiumBy.XPATH,
            "(//android.widget.Button[@content-desc='Won pull'])[1]",
        )
        print("Tug of War: Waiting for the first Won pull button.")
        try:
            wait_until(
                self.driver,
                EC.element_to_be_clickable(first_won_pull_locator),
            ).click()
            print("Tug of War: First Won pull button clicked.")
        except TimeoutException as error:
            raise TimeoutException(
                "Tug of War: First Won pull button was not found or clickable."
            ) from error

        print("Tug of War: Waiting for the End pull pop-up.")
        try:
            wait_until(
                self.driver,
                EC.element_to_be_clickable(self.END_PULL_BUTTON),
            ).click()
            print("Tug of War: End pull button clicked.")
        except TimeoutException as error:
            raise TimeoutException(
                "Tug of War: End pull pop-up was not found or clickable."
            ) from error

        print("Tug of War: Waiting 10 seconds before Start pull 2.")
        time.sleep(10)
        start_pull_two_locator = (
            AppiumBy.ACCESSIBILITY_ID,
            Texts.START_PULL_TWO,
        )
        try:
            wait_until(
                self.driver,
                EC.element_to_be_clickable(start_pull_two_locator),
            ).click()
            print("Tug of War: Start pull 2 button clicked.")
        except TimeoutException as error:
            raise TimeoutException(
                "Tug of War: Start pull 2 button was not found or clickable."
            ) from error

        print("Tug of War: Waiting 5 seconds before Pause.")
        time.sleep(5)
        pause_locator = (AppiumBy.ACCESSIBILITY_ID, Texts.PAUSE)
        try:
            wait_until(
                self.driver,
                EC.element_to_be_clickable(pause_locator),
            ).click()
            print("Tug of War: Pause button clicked.")
        except TimeoutException as error:
            raise TimeoutException(
                "Tug of War: Pause button was not found or clickable."
            ) from error

        print("Tug of War: Waiting 10 seconds before Resume.")
        time.sleep(10)
        resume_locator = (AppiumBy.ACCESSIBILITY_ID, Texts.RESUME)
        try:
            wait_until(
                self.driver,
                EC.element_to_be_clickable(resume_locator),
            ).click()
            print("Tug of War: Resume button clicked.")
        except TimeoutException as error:
            raise TimeoutException(
                "Tug of War: Resume button was not found or clickable."
            ) from error

        print("Tug of War: Waiting 10 seconds before the second Won pull.")
        time.sleep(10)
        second_won_pull_locator = (
            AppiumBy.XPATH,
            "(//android.widget.Button[@content-desc='Won pull'])[2]",
        )
        try:
            wait_until(
                self.driver,
                EC.element_to_be_clickable(second_won_pull_locator),
            ).click()
            print("Tug of War: Second Won pull button clicked.")
        except TimeoutException as error:
            raise TimeoutException(
                "Tug of War: Second Won pull button was not found or clickable."
            ) from error

        print("Tug of War: Waiting for the second End pull pop-up.")
        try:
            wait_until(
                self.driver,
                EC.element_to_be_clickable(self.END_PULL_BUTTON),
            ).click()
            print("Tug of War: End pull button clicked for Pull 2.")
        except TimeoutException as error:
            raise TimeoutException(
                "Tug of War: End pull pop-up was not found or clickable."
            ) from error

        print("Tug of War: Waiting 10 seconds before Start pull 3.")
        time.sleep(10)
        start_pull_three_locator = (
            AppiumBy.ACCESSIBILITY_ID,
            Texts.START_PULL_THREE,
        )
        try:
            wait_until(
                self.driver,
                EC.element_to_be_clickable(start_pull_three_locator),
            ).click()
            print("Tug of War: Start pull 3 button clicked.")
        except TimeoutException as error:
            raise TimeoutException(
                "Tug of War: Start pull 3 button was not found or clickable."
            ) from error

        print("Tug of War: Waiting 10 seconds before End pull for Pull 3.")
        time.sleep(10)
        try:
            wait_until(
                self.driver,
                EC.element_to_be_clickable(self.END_PULL_BUTTON),
            ).click()
            print("Tug of War: End pull button clicked for Pull 3.")
        except TimeoutException as error:
            raise TimeoutException(
                "Tug of War: Pull 3 End pull pop-up was not found or clickable."
            ) from error

        keep_playing_locator = (
            AppiumBy.ACCESSIBILITY_ID,
            Texts.KEEP_PLAYING,
        )
        print("Tug of War: Waiting for Keep playing.")
        try:
            wait_until(
                self.driver,
                EC.element_to_be_clickable(keep_playing_locator),
            ).click()
            print("Tug of War: Keep playing button clicked.")
        except TimeoutException as error:
            raise TimeoutException(
                "Tug of War: Keep playing button was not found or clickable."
            ) from error

        print("Tug of War: Waiting 10 seconds before the second Won pull.")
        time.sleep(10)
        try:
            wait_until(
                self.driver,
                EC.element_to_be_clickable(second_won_pull_locator),
            ).click()
            print("Tug of War: Second Won pull button clicked after Keep playing.")
        except TimeoutException as error:
            raise TimeoutException(
                "Tug of War: Second Won pull button was not found or clickable "
                "after Keep playing."
            ) from error

        print("Tug of War: Waiting for the final Pull 3 End pull pop-up.")
        try:
            wait_until(
                self.driver,
                EC.element_to_be_clickable(self.END_PULL_BUTTON),
            ).click()
            print("Tug of War: End pull button clicked after Pull 3.")
        except TimeoutException as error:
            raise TimeoutException(
                "Tug of War: Final Pull 3 End pull pop-up was not found or clickable."
            ) from error

    def finish_match_and_review_tabs(self, team_identifier):
        print("Tug of War: Scrolling to Finish Match.")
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
        print("Tug of War: Finish Match clicked.")

        self._click_tab(self.INFO_TAB, Texts.INFO_TAB)
        self._slow_scroll_to_edge("down", Texts.INFO_LABEL)
        self._slow_scroll_to_edge("up", Texts.INFO_LABEL)
        print("Tug of War: Info tab reviewed.")

        self._click_tab(self.SUMMARY_TAB, Texts.SUMMARY_TAB)
        self._slow_scroll_to_edge("down", Texts.SUMMARY_LABEL)
        self._slow_scroll_to_edge("up", Texts.SUMMARY_LABEL)
        print("Tug of War: Summary tab reviewed.")

        self._click_tab(self.SQUADS_TAB, Texts.SQUADS_TAB)
        self._slow_scroll_for("up", 5)
        self._slow_scroll_for("down", 2)

        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.OPPONENT_TEAM_LINEUP_TAB),
        ).click()
        print("Tug of War: Opponent lineup opened.")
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
        print("Tug of War: Logs tab reviewed.")

        self._click_tab(self.PHOTOS_TAB, Texts.PHOTOS_TAB)
        self._slow_scroll_for("up", 5)
        self._slow_scroll_for("down", 2)
        print("Tug of War: Photos tab reviewed.")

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
        print("Tug of War: Like button clicked.")

    def _select_five_nonplaying_players(self, select_you_first=False):
        picker_locator = (
            AppiumBy.XPATH,
            self.PLAYER_PICKER[1]
            % (
                self._xpath_literal(Texts.SELECT_PLAYERS),
                self._xpath_literal(self.PLAYER_COUNT_SEPARATOR),
            ),
        )

        def selected_count():
            description = self.driver.find_element(
                *picker_locator
            ).get_attribute("contentDescription") or ""
            for line in description.splitlines():
                if self.PLAYER_COUNT_SEPARATOR in line:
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
        while time.monotonic() < deadline and selected_count() < 3:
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

        if selected_count() != 3:
            raise RuntimeError(Texts.EXACTLY_THREE_PLAYERS_REQUIRED)
