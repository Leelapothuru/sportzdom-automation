# The app can log in with any user,
# but the logged-in user must have a Handball team. eg: user.112 login

import time

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC

from pages.football_play_page import FootballPlayPage
from utils.handball_score_texts import HandballScoreTexts as Texts
from utils.waits import wait_until


class HandballScorePage(FootballPlayPage):
    HANDBALL_CARD = (
        AppiumBy.XPATH,
        f'//android.widget.ImageView[@content-desc="{Texts.HANDBALL}"]',
    )
    FOOTBALL_CARD = HANDBALL_CARD

    def run_full_match_flow(
        self,
        opponent_team_search,
        opponent_team_identifier,
        match_duration_minutes,
        venue_search,
        venue_expected_location,
    ):
        driver = self.driver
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
            driver,
            EC.visibility_of_element_located(self.MATCH_CONFIRMATION),
        )

        select_players_locator = (
            AppiumBy.ACCESSIBILITY_ID,
            Texts.SELECT_PLAYERS,
        )
        window_size = driver.get_window_size()
        while True:
            try:
                wait_until(
                    driver,
                    EC.visibility_of_element_located(select_players_locator),
                )
                break
            except TimeoutException:
                wait_until(
                    driver,
                    EC.visibility_of_element_located(self.MATCH_CONFIRMATION),
                )
                can_scroll_more = driver.execute_script(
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
                    for element in driver.find_elements(*select_players_locator)
                ):
                    break
                if not can_scroll_more:
                    raise TimeoutException(
                        Texts.SELECT_PLAYERS_BUTTON_NOT_FOUND
                    )

        wait_until(
            driver,
            EC.visibility_of_element_located(self.MATCH_CONFIRMATION),
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(select_players_locator),
        ).click()

        _select_five_nonplaying_players(driver, select_you_first=True)
        wait_until(
            driver,
            EC.element_to_be_clickable(
                (AppiumBy.ACCESSIBILITY_ID, Texts.CONTINUE)
            ),
        ).click()

        wait_until(
            driver,
            EC.element_to_be_clickable(
                (AppiumBy.ACCESSIBILITY_ID, Texts.SKIP_CHOOSE_CAPTAIN)
            ),
        ).click()
        captain_option_locator = (
            AppiumBy.XPATH,
            "(//android.widget.Button[@content-desc="
            f"{self._xpath_literal(Texts.CAPTAIN_OPTION)}])[1]",
        )
        goalkeeper_option_locator = (
            AppiumBy.XPATH,
            "(//android.widget.Button[@content-desc="
            f"{self._xpath_literal(Texts.GOALKEEPER_OPTION)}])[2]",
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(captain_option_locator),
        ).click()
        wait_until(
            driver,
            EC.element_to_be_clickable(goalkeeper_option_locator),
        ).click()

        wait_until(
            driver,
            EC.element_to_be_clickable(
                (AppiumBy.ACCESSIBILITY_ID, Texts.CONFIRM_LINEUP)
            ),
        ).click()

        team_lineup_locator = (
            AppiumBy.XPATH,
            "//*[@clickable='true' "
            "and contains(translate(normalize-space(@content-desc), "
            "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '10') "
            "and contains(translate(normalize-space(@content-desc), "
            "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'handball')]",
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(team_lineup_locator),
        ).click()

        select_players_locator = (
            AppiumBy.ACCESSIBILITY_ID,
            Texts.SELECT_PLAYERS,
        )
        window_size = driver.get_window_size()
        scroll_deadline = time.monotonic() + 60
        while time.monotonic() < scroll_deadline:
            if any(
                element.is_displayed()
                for element in driver.find_elements(*select_players_locator)
            ):
                break
            can_scroll_more = driver.execute_script(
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
                for element in driver.find_elements(*select_players_locator)
            ):
                break
            if not can_scroll_more:
                raise TimeoutException(
                    Texts.SELECT_PLAYERS_BUTTON_NOT_FOUND
                )
        else:
            raise TimeoutException(
                Texts.SELECT_PLAYERS_BUTTON_NOT_VISIBLE
            )

        wait_until(
            driver,
            EC.element_to_be_clickable(select_players_locator),
        ).click()

        _select_five_nonplaying_players(driver)
        wait_until(
            driver,
            EC.element_to_be_clickable(
                (AppiumBy.ACCESSIBILITY_ID, Texts.CONTINUE)
            ),
        ).click()
        wait_until(
            driver,
            EC.element_to_be_clickable(
                (AppiumBy.ACCESSIBILITY_ID, Texts.SKIP_CHOOSE_CAPTAIN)
            ),
        ).click()
        wait_until(
            driver,
            EC.element_to_be_clickable(captain_option_locator),
        ).click()
        wait_until(
            driver,
            EC.element_to_be_clickable(goalkeeper_option_locator),
        ).click()
        confirm_lineup_locator = (
            AppiumBy.ACCESSIBILITY_ID,
            Texts.CONFIRM_LINEUP,
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(confirm_lineup_locator),
        ).click()
        wait_until(
            driver,
            EC.invisibility_of_element_located(confirm_lineup_locator),
        )

        window_size = driver.get_window_size()
        scroll_area_height = int(window_size["height"] * 0.70)
        scroll_percent = 0.65
        scroll_speed = max(1, round(scroll_area_height * scroll_percent / 5))
        driver.execute_script(
            "mobile: scrollGesture",
            {
                "left": int(window_size["width"] * 0.05),
                "top": int(window_size["height"] * 0.15),
                "width": int(window_size["width"] * 0.90),
                "height": scroll_area_height,
                "direction": "up",
                "percent": scroll_percent,
                "speed": scroll_speed,
            },
        )

        select_scorer_locator = (
            AppiumBy.ACCESSIBILITY_ID,
            Texts.SELECT_SCORER,
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(select_scorer_locator),
        ).click()
        _select_player_marked_you(driver)
        wait_until(
            driver,
            EC.element_to_be_clickable(
                (AppiumBy.ACCESSIBILITY_ID, Texts.SET_AS_SCORER)
            ),
        ).click()
        time.sleep(10)

        go_for_toss_locator = (AppiumBy.ACCESSIBILITY_ID, Texts.GO_FOR_TOSS)
        go_for_toss = wait_until(
            driver,
            EC.visibility_of_element_located(go_for_toss_locator),
        )
        if not go_for_toss.is_enabled():
            raise RuntimeError(Texts.GO_FOR_TOSS_DISABLED)
        wait_until(
            driver,
            EC.element_to_be_clickable(go_for_toss_locator),
        ).click()

        wait_until(
            driver,
            EC.element_to_be_clickable(
                (AppiumBy.ACCESSIBILITY_ID, Texts.FLIP_COIN)
            ),
        ).click()

        team_10_locator = (
            AppiumBy.XPATH,
            "//*[@clickable='true' and "
            "contains(translate(normalize-space(@content-desc), "
            "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '10') "
            "and contains(translate(normalize-space(@content-desc), "
            "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'handball')]",
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(team_10_locator),
        ).click()

        goal_post_locator = (AppiumBy.ACCESSIBILITY_ID, Texts.GOAL_POST)
        _scroll_until_visible(driver, goal_post_locator, Texts.GOAL_POST, "up")
        wait_until(
            driver,
            EC.element_to_be_clickable(goal_post_locator),
        ).click()

        start_playing_locator = (
            AppiumBy.ACCESSIBILITY_ID,
            Texts.START_PLAYING,
        )
        _scroll_until_visible(
            driver, start_playing_locator, Texts.START_PLAYING, "down"
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(start_playing_locator),
        ).click()

        play_button_locator = (
            AppiumBy.XPATH,
            "//android.view.View[@content-desc="
            f"{self._xpath_literal(Texts.FIRST_HALF_CLOCK_DESCRIPTION)}]"
            "/android.widget.Button[1]",
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(play_button_locator),
        ).click()

        selected_match_players = set()
        match_player_locator = (
            AppiumBy.XPATH,
            "//android.widget.ImageView[@clickable='true' "
            "and normalize-space(@content-desc)!='']",
        )
        window_size = driver.get_window_size()

        def select_another_match_player():
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                for player in driver.find_elements(*match_player_locator):
                    description = _player_description(player)
                    if not description:
                        continue
                    player_key = _player_key(description)
                    bounds = player.rect
                    if (
                        player.is_displayed()
                        and player.is_enabled()
                        and bounds["y"] >= int(window_size["height"] * 0.15)
                        and bounds["y"] + bounds["height"]
                        <= int(window_size["height"] * 0.92)
                        and player_key not in selected_match_players
                    ):
                        player.click()
                        selected_match_players.add(player_key)
                        return

                driver.execute_script(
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

        plus_one_locator = (
            AppiumBy.XPATH,
            "(//android.widget.Button[@content-desc="
            f"{self._xpath_literal(Texts.SCORE_ONE)}])[1]",
        )
        seven_m_goal_locator = (
            AppiumBy.XPATH,
            "(//android.widget.Button[@content-desc="
            f"{self._xpath_literal(Texts.SCORE_ONE)}])[2]",
        )
        done_locator = (AppiumBy.ACCESSIBILITY_ID, Texts.DONE)

        def finish_score_action():
            wait_until(
                driver,
                EC.element_to_be_clickable(done_locator),
            ).click()
            wait_until(
                driver,
                EC.invisibility_of_element_located(done_locator),
            )

        select_another_match_player()
        wait_until(
            driver,
            EC.element_to_be_clickable(plus_one_locator),
        ).click()
        finish_score_action()

        select_another_match_player()
        wait_until(
            driver,
            EC.element_to_be_clickable(seven_m_goal_locator),
        ).click()
        finish_score_action()

        select_another_match_player()
        foul_plus_locator = (
            AppiumBy.XPATH,
            '//android.widget.FrameLayout[@resource-id="android:id/content"]'
            '/android.widget.FrameLayout/android.widget.FrameLayout'
            '/android.view.View/android.view.View/android.view.View[2]'
            '/android.view.View/android.view.View[3]'
            '/android.widget.Button[6]',
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(foul_plus_locator),
        ).click()
        finish_score_action()

        select_another_match_player()
        blue_card_locator = (
            AppiumBy.XPATH,
            '//android.widget.FrameLayout[@resource-id="android:id/content"]'
            '/android.widget.FrameLayout/android.widget.FrameLayout'
            '/android.view.View/android.view.View/android.view.View[2]'
            '/android.view.View/android.view.View[3]'
            '/android.widget.Button[8]',
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(blue_card_locator),
        ).click()
        finish_score_action()

        end_locator = (AppiumBy.ACCESSIBILITY_ID, Texts.END)
        _scroll_until_visible(driver, end_locator, Texts.END, "up")
        wait_until(
            driver,
            EC.element_to_be_clickable(end_locator),
        ).click()

        end_period_locators = (
            (AppiumBy.ACCESSIBILITY_ID, Texts.END_PERIOD),
            (
                AppiumBy.ANDROID_UIAUTOMATOR,
                f"new UiSelector().text({self._xpath_literal(Texts.END_PERIOD)})",
            ),
            (
                AppiumBy.ANDROID_UIAUTOMATOR,
                f"new UiSelector().description({self._xpath_literal(Texts.END_PERIOD)})",
            ),
        )
        end_period_element = None
        for end_period_locator in end_period_locators:
            try:
                end_period_element = wait_until(
                    driver,
                    EC.element_to_be_clickable(end_period_locator),
                    timeout=10,
                )
                break
            except TimeoutException:
                continue
        if end_period_element is None:
            raise TimeoutException(
                Texts.END_PERIOD_POPUP_NOT_VISIBLE
            )
        end_period_element.click()

        time.sleep(30)

        second_half_play_locator = (
            AppiumBy.XPATH,
            "//android.view.View[@content-desc="
            f"{self._xpath_literal(Texts.SECOND_HALF_CLOCK_DESCRIPTION)}]"
            '/android.widget.Button[1]',
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(second_half_play_locator),
        ).click()

        opponent_team_locator = (
            AppiumBy.XPATH,
            "//android.view.View[@content-desc="
            f"{self._xpath_literal(Texts.TEAM_ON_COURT.format(opponent_team_identifier))}]",
        )
        _scroll_until_visible(
            driver,
            opponent_team_locator,
            Texts.OPPONENT_TEAM_DISPLAY.format(opponent_team_identifier),
            "down",
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(opponent_team_locator),
        ).click()
        wait_until(
            driver,
            EC.visibility_of_element_located(opponent_team_locator),
        )

        offside_plus_locator = (
            AppiumBy.XPATH,
            '//android.widget.FrameLayout[@resource-id="android:id/content"]'
            '/android.widget.FrameLayout/android.widget.FrameLayout'
            '/android.view.View/android.view.View/android.view.View[2]'
            '/android.view.View/android.view.View[3]'
            '/android.widget.Button[8]',
        )
        select_another_match_player()
        wait_until(
            driver,
            EC.element_to_be_clickable(offside_plus_locator),
        ).click()
        finish_score_action()

        yellow_card_plus_locator = (
            AppiumBy.XPATH,
            '//android.widget.FrameLayout[@resource-id="android:id/content"]'
            '/android.widget.FrameLayout/android.widget.FrameLayout'
            '/android.view.View/android.view.View/android.view.View[2]'
            '/android.view.View/android.view.View[3]'
            '/android.widget.Button[10]',
        )
        select_another_match_player()
        wait_until(
            driver,
            EC.element_to_be_clickable(yellow_card_plus_locator),
        ).click()
        finish_score_action()

        red_card_plus_locator = (
            AppiumBy.XPATH,
            '//android.widget.FrameLayout[@resource-id="android:id/content"]'
            '/android.widget.FrameLayout/android.widget.FrameLayout'
            '/android.view.View/android.view.View/android.view.View[2]'
            '/android.view.View/android.view.View[3]'
            '/android.widget.Button[10]',
        )
        select_another_match_player()
        wait_until(
            driver,
            EC.element_to_be_clickable(red_card_plus_locator),
        ).click()
        finish_score_action()

        two_minute_suspension_locator = (
            AppiumBy.XPATH,
            '//android.widget.FrameLayout[@resource-id="android:id/content"]'
            '/android.widget.FrameLayout/android.widget.FrameLayout'
            '/android.view.View/android.view.View/android.view.View[2]'
            '/android.view.View/android.view.View[3]'
            '/android.widget.Button[12]',
        )
        select_another_match_player()
        wait_until(
            driver,
            EC.element_to_be_clickable(two_minute_suspension_locator),
        ).click()
        finish_score_action()

        red_card_locator = (
            AppiumBy.XPATH,
            '//android.widget.FrameLayout[@resource-id="android:id/content"]'
            '/android.widget.FrameLayout/android.widget.FrameLayout'
            '/android.view.View/android.view.View/android.view.View[2]'
            '/android.view.View/android.view.View[3]'
            '/android.widget.Button[14]',
        )
        select_another_match_player()
        wait_until(
            driver,
            EC.element_to_be_clickable(red_card_locator),
        ).click()
        finish_score_action()

        end_match_period_locator = (
            AppiumBy.XPATH,
            "//android.widget.Button[@content-desc="
            f"{self._xpath_literal(Texts.END)}]",
        )
        _scroll_until_visible(
            driver,
            end_match_period_locator,
            Texts.END,
            "up",
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(end_match_period_locator),
        ).click()

        end_match_confirmation_locators = (
            (AppiumBy.ACCESSIBILITY_ID, Texts.END_PERIOD),
            (
                AppiumBy.ANDROID_UIAUTOMATOR,
                f"new UiSelector().text({self._xpath_literal(Texts.END_PERIOD)})",
            ),
            (
                AppiumBy.ANDROID_UIAUTOMATOR,
                f"new UiSelector().description({self._xpath_literal(Texts.END_PERIOD)})",
            ),
        )
        end_match_confirmation = None
        for confirmation_locator in end_match_confirmation_locators:
            try:
                end_match_confirmation = wait_until(
                    driver,
                    EC.element_to_be_clickable(confirmation_locator),
                    timeout=10,
                )
                break
            except TimeoutException:
                continue
        if end_match_confirmation is None:
            raise TimeoutException(
                Texts.END_PERIOD_CONFIRMATION_NOT_VISIBLE
            )
        end_match_confirmation.click()

        finish_match_locator = (
            AppiumBy.XPATH,
            "//android.widget.Button[@content-desc="
            f"{self._xpath_literal(Texts.FINISH_MATCH)}]",
        )
        _scroll_until_visible(
            driver,
            finish_match_locator,
            Texts.FINISH_MATCH,
            "down",
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(finish_match_locator),
        ).click()
        wait_until(
            driver,
            EC.element_to_be_clickable(finish_match_locator),
        ).click()

        info_tab_locator = (
            AppiumBy.XPATH,
            "//android.view.View[@content-desc="
            f"{self._xpath_literal(Texts.INFO_TAB)}]",
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(info_tab_locator),
        ).click()
        _slow_scroll_to_edge(driver, "down", Texts.INFO_LABEL)
        _slow_scroll_to_edge(driver, "up", Texts.INFO_LABEL)

        summary_tab_locator = (
            AppiumBy.XPATH,
            "//android.view.View[@content-desc="
            f"{self._xpath_literal(Texts.SUMMARY_TAB)}]",
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(summary_tab_locator),
        ).click()
        _slow_scroll_to_edge(driver, "down", Texts.SUMMARY_LABEL)
        _slow_scroll_to_edge(driver, "up", Texts.SUMMARY_LABEL)

        squads_tab_locator = (
            AppiumBy.XPATH,
            '//android.view.View[@content-desc="Squads\nTab 3 of 5"]',
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(squads_tab_locator),
        ).click()
        _slow_scroll_for(driver, "up", 5)
        _slow_scroll_for(driver, "down", 2)

        opponent_team_locator = (
            AppiumBy.XPATH,
            "//android.view.View[@content-desc="
            f"{self._xpath_literal(opponent_team_identifier + Texts.TEAM_ACCESSIBILITY_SUFFIX)}]",
        )
        opponent_team_fallback_locator = (
            AppiumBy.XPATH,
            "//*[@clickable='true' "
            "and contains(translate(normalize-space(@content-desc), "
            f"'{Texts.ASCII_UPPERCASE}', '{Texts.ASCII_LOWERCASE}'), "
            f"{self._xpath_literal(opponent_team_identifier.casefold())}) "
            "and contains(translate(normalize-space(@content-desc), "
            f"'{Texts.ASCII_UPPERCASE}', '{Texts.ASCII_LOWERCASE}'), "
            f"{self._xpath_literal(Texts.TEAM_ACCESSIBILITY_SUFFIX)})]",
        )
        opponent_team_element = None
        for locator in (opponent_team_locator, opponent_team_fallback_locator):
            matches = driver.find_elements(*locator)
            for element in matches:
                if element.is_displayed():
                    opponent_team_element = element
                    break
            if opponent_team_element:
                break
        if opponent_team_element is None:
            raise TimeoutException(
                Texts.TEAM_NOT_VISIBLE.format(opponent_team_identifier)
            )
        opponent_team_element.click()
        _slow_scroll_for(driver, "down", 5)
        _slow_scroll_for(driver, "up", 2)

        close_popup_locator = (
            AppiumBy.ACCESSIBILITY_ID,
            Texts.CLOSE,
        )
        close_popup_matches = driver.find_elements(*close_popup_locator)
        if close_popup_matches and close_popup_matches[0].is_displayed():
            close_popup_matches[0].click()
            time.sleep(1)

        logs_tab_locator = (
            AppiumBy.XPATH,
            "//android.view.View[@content-desc="
            f"{self._xpath_literal(Texts.LOGS_TAB)}]",
        )
        logs_tab_fallback_locator = (
            AppiumBy.XPATH,
            "//*[@clickable='true' and "
            f"contains(normalize-space(@content-desc), "
            f"{self._xpath_literal(Texts.LOGS_LABEL)})]",
        )
        logs_tab_element = None
        for _ in range(8):
            for locator in (logs_tab_locator, logs_tab_fallback_locator):
                matches = driver.find_elements(*locator)
                for element in matches:
                    if element.is_displayed():
                        logs_tab_element = element
                        break
                if logs_tab_element:
                    break
            if logs_tab_element:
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
        if logs_tab_element is None:
            with open(
                "inspect_output/handball_logs_live_timeout.xml",
                "w",
                encoding="utf-8",
            ) as source_file:
                source_file.write(driver.page_source)
            raise TimeoutException(Texts.LOGS_TAB_NOT_VISIBLE)
        logs_tab_element.click()
        _slow_scroll_for(driver, "up", 5)
        _slow_scroll_for(driver, "down", 2)

        photos_tab_locator = (
            AppiumBy.XPATH,
            "//android.view.View[@content-desc="
            f"{self._xpath_literal(Texts.PHOTOS_TAB)}]",
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(photos_tab_locator),
        ).click()
        _slow_scroll_for(driver, "up", 5)
        _slow_scroll_for(driver, "down", 2)

        wait_until(
            driver,
            EC.element_to_be_clickable(summary_tab_locator),
        ).click()

        like_icon_locator = (
            AppiumBy.XPATH,
            "//android.view.View[@content-desc="
            f"{self._xpath_literal(Texts.LIKE_COUNT)}]",
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(like_icon_locator),
        ).click()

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
                "//*[@clickable='true' and starts-with(@content-desc, "
                f"{self._xpath_literal(Texts.MYSELF_PREFIX)})]",
            )
            if select_whom_cards:
                select_whom_cards[0].click()
                time.sleep(1)
                play_now_cards = self.driver.find_elements(
                    AppiumBy.XPATH,
                    "//*[@clickable='true' and starts-with(@content-desc, "
                    f"{self._xpath_literal(Texts.PLAY_NOW_PREFIX)})]",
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

            if self.driver.find_elements(*self.HANDBALL_CARD):
                wait_until(
                    self.driver,
                    EC.element_to_be_clickable(self.HANDBALL_CARD),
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
                    search_fields[0].send_keys(Texts.HANDBALL)
                    continue

            time.sleep(0.5)

        source_path = "inspect_output/handball_open_play_timeout.xml"
        with open(source_path, "w", encoding="utf-8") as source_file:
            source_file.write(self.driver.page_source)
        raise TimeoutException(
            Texts.PLAY_NOW_FLOW_NOT_REACHED.format(source_path)
        )

    def _scroll_down_until_football_found(self):
        deadline = time.monotonic() + self.timeout
        search_fields = self.driver.find_elements(
            AppiumBy.CLASS_NAME,
            "android.widget.EditText",
        )
        if not search_fields:
            raise TimeoutException(
                Texts.HANDBALL_SEARCH_FIELD_NOT_FOUND
            )
        search_field = search_fields[0]
        search_field.click()
        search_field.send_keys(Texts.HANDBALL)

        while time.monotonic() < deadline:
            if self.driver.find_elements(*self.HANDBALL_CARD):
                return
            time.sleep(0.25)

        raise TimeoutException(
            Texts.HANDBALL_OPTION_NOT_FOUND
        )

    def _opponent_team_locator(self, team_identifier):
        return (
            AppiumBy.XPATH,
            "//*[@clickable='true' and contains(@content-desc, '%s') "
            "and contains(translate(normalize-space(@content-desc), "
            "'%s', '%s'), %s)]"
            % (
                Texts.TEAM_MEMBERS_MARKER,
                Texts.ASCII_UPPERCASE,
                Texts.ASCII_LOWERCASE,
                self._xpath_literal(team_identifier.casefold()),
            ),
        )


def _player_description(player):
    description = player.get_attribute("contentDescription") or ""
    text = player.get_attribute("text") or ""
    return "\n".join(value for value in (description, text) if value)


def _player_key(description):
    return description.splitlines()[0].strip()


def _is_player_playing(description):
    return any(
        Texts.PLAYING in line.casefold()
        for line in description.splitlines()
    )


def _scroll_player_list(driver, scroll_view, direction):
    before = driver.page_source
    driver.execute_script(
        "mobile: scrollGesture",
        {
            "elementId": scroll_view.id,
            "direction": direction,
            "percent": 0.65,
        },
    )
    return driver.page_source != before


def _scroll_until_visible(driver, locator, element_name, direction, timeout=60):
    window_size = driver.get_window_size()
    deadline = time.monotonic() + timeout
    scroll_view_locator = (
        AppiumBy.XPATH,
        "//android.widget.ScrollView[@scrollable='true']",
    )

    while time.monotonic() < deadline:
        if any(
            element.is_displayed()
            for element in driver.find_elements(*locator)
        ):
            return

        scroll_view_elements = driver.find_elements(*scroll_view_locator)
        if scroll_view_elements:
            before_scroll = driver.page_source
            driver.execute_script(
                "mobile: scrollGesture",
                {
                    "elementId": scroll_view_elements[0].id,
                    "direction": direction,
                    "percent": 0.85,
                    "speed": 300,
                },
            )
            if before_scroll == driver.page_source:
                time.sleep(0.5)
        else:
            driver.execute_script(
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
            for element in driver.find_elements(*locator)
        ):
            return

    raise TimeoutException(
        Texts.ELEMENT_NOT_VISIBLE_AFTER_SCROLL.format(element_name, direction)
    )


def _slow_scroll_to_edge(driver, direction, page_name, timeout=120):
    window_size = driver.get_window_size()
    deadline = time.monotonic() + timeout
    scroll_view_locator = (
        AppiumBy.XPATH,
        "//android.widget.ScrollView[@scrollable='true']",
    )

    while time.monotonic() < deadline:
        scroll_views = driver.find_elements(*scroll_view_locator)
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

        if not driver.execute_script("mobile: scrollGesture", gesture):
            return

    edge = "bottom" if direction == "down" else "top"
    raise TimeoutException(
        Texts.SCROLL_EDGE_NOT_REACHED.format(page_name, edge)
    )


def _slow_scroll_for(driver, direction, seconds):
    window_size = driver.get_window_size()
    scroll_view_locator = (
        AppiumBy.XPATH,
        "//android.widget.ScrollView[@scrollable='true']",
    )
    deadline = time.monotonic() + seconds

    while time.monotonic() < deadline:
        scroll_views = driver.find_elements(*scroll_view_locator)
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
        driver.execute_script("mobile: scrollGesture", gesture)
        time.sleep(0.25)


def _select_player_marked_you(driver, exclude_playing=False):
    user_description_locator = (
        AppiumBy.XPATH,
        "//*[@clickable='true' and contains(@content-desc, "
        f"{Texts.PLAYER_MARKED_YOU!r})]",
    )
    user_label_locator = (
        AppiumBy.XPATH,
        f"//*[normalize-space(@text)={Texts.PLAYER_MARKED_YOU!r} "
        f"or normalize-space(@content-desc)={Texts.PLAYER_MARKED_YOU!r}]"
        "/ancestor::*[@clickable='true' "
        "and (@class='android.widget.ImageView' "
        "or @class='android.view.View')][1]",
    )
    scroll_view_locator = (
        AppiumBy.XPATH,
        "//android.widget.ScrollView[@scrollable='true']",
    )
    deadline = time.monotonic() + 60

    while time.monotonic() < deadline:
        candidates = driver.find_elements(*user_description_locator)
        candidates.extend(driver.find_elements(*user_label_locator))
        for player in candidates:
            description = _player_description(player)
            if (
                any(
                    line.strip().casefold() == Texts.PLAYER_MARKED_YOU.casefold()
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
                return _player_key(description)

        scroll_view = wait_until(
            driver,
            EC.presence_of_element_located(scroll_view_locator),
        )
        if not _scroll_player_list(driver, scroll_view, "down"):
            break

    if exclude_playing:
        raise RuntimeError(
            Texts.ELIGIBLE_SELF_PLAYER_NOT_FOUND
        )
    raise RuntimeError(Texts.PLAYER_NOT_FOUND)


def _select_five_nonplaying_players(driver, select_you_first=False):
    picker_locator = (
        AppiumBy.XPATH,
        "//android.view.View[contains(@content-desc, "
        f"{Texts.SELECT_PLAYERS!r}) and contains(@content-desc, "
        f"{Texts.PLAYER_COUNT_SEPARATOR!r})]",
    )
    scroll_view_locator = (
        AppiumBy.XPATH,
        "//android.widget.ScrollView[@scrollable='true']",
    )
    player_rows_locator = (
        AppiumBy.XPATH,
        "//android.widget.ImageView[@clickable='true']",
    )

    def selected_count():
        description = driver.find_element(*picker_locator).get_attribute(
            "contentDescription"
        ) or ""
        for line in description.splitlines():
            if Texts.PLAYER_COUNT_SEPARATOR in line:
                try:
                    return int(line.split("/", 1)[0].strip())
                except ValueError as error:
                    raise RuntimeError(
                        Texts.PLAYER_PICKER_COUNT_INVALID
                    ) from error
        raise RuntimeError(Texts.PLAYER_PICKER_COUNT_NOT_FOUND)

    wait_until(driver, EC.presence_of_element_located(picker_locator))
    if selected_count() != 0:
        raise RuntimeError(
            Texts.PLAYER_PICKER_MUST_START_EMPTY
        )

    def scroll_to_top():
        scroll_to_top_deadline = time.monotonic() + 60
        while time.monotonic() < scroll_to_top_deadline:
            scroll_view = wait_until(
                driver,
                EC.presence_of_element_located(scroll_view_locator),
            )
            if not _scroll_player_list(driver, scroll_view, "up"):
                return
        raise RuntimeError(Texts.PLAYER_LIST_NOT_AT_TOP)

    selected_players = set()
    scroll_to_top()

    if select_you_first:
        you_player_key = _select_player_marked_you(driver)
        wait_until(
            driver,
            lambda current_driver: selected_count() == 1,
        )
        selected_players.add(you_player_key)
        scroll_to_top()

    deadline = time.monotonic() + 180

    while time.monotonic() < deadline and selected_count() < 5:
        player_to_select = None
        for player in driver.find_elements(*player_rows_locator):
            description = _player_description(player)
            if not description:
                continue
            if (
                _is_player_playing(description)
                or Texts.ADD_PLAYER in description.casefold()
                or _player_key(description) in selected_players
                or player.get_attribute("selected") == "true"
                or not player.is_displayed()
                or not player.is_enabled()
            ):
                continue
            player_to_select = (player, _player_key(description))
            break

        if player_to_select is None:
            scroll_view = wait_until(
                driver,
                EC.presence_of_element_located(scroll_view_locator),
            )
            if not _scroll_player_list(driver, scroll_view, "down"):
                raise RuntimeError(
                    Texts.NOT_ENOUGH_ELIGIBLE_PLAYERS
                )
            continue

        player, key = player_to_select
        previous_count = selected_count()
        for attempt in range(2):
            player.click()
            try:
                wait_until(
                    driver,
                    lambda current_driver: (
                        selected_count() == previous_count + 1
                        or player.get_attribute("selected") == "true"
                    ),
                )
                break
            except TimeoutException:
                if attempt == 1:
                    raise RuntimeError(
                        Texts.PLAYER_SELECTION_NOT_UPDATED.format(
                            key, previous_count, selected_count()
                        )
                    )
        selected_players.add(key)

    if selected_count() != 5:
        raise RuntimeError(Texts.EXACTLY_FIVE_PLAYERS_REQUIRED)


