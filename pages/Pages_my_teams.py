import re

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.support import expected_conditions as EC

from utils.my_teams_texts import MyTeamsTexts as Texts
from utils.waits import wait_until


class MyTeamsPage:
    PROFILE_ICON = (
        AppiumBy.XPATH,
        "//*[@clickable='true']",
    )
    PROFILE_ICON_X_RATIO = 0.08
    PROFILE_ICON_Y_RATIO = 0.068
    PROFILE_ICON_X_TOLERANCE_RATIO = 0.04
    PROFILE_ICON_Y_TOLERANCE_RATIO = 0.04
    PROFILE_ICON_MAX_WIDTH_RATIO = 0.2
    PROFILE_ICON_MAX_HEIGHT_RATIO = 0.12
    MY_TEAMS = (AppiumBy.ACCESSIBILITY_ID, Texts.MY_TEAMS)
    CREATE_TEAM = (
        AppiumBy.XPATH,
        '//android.view.View[@content-desc="%s"]' % Texts.CREATE_TEAM_TAB,
    )
    CREATE_ANOTHER_TEAM = (
        AppiumBy.ACCESSIBILITY_ID,
        Texts.CREATE_ANOTHER_TEAM,
    )
    TEAM_NAME_FIELD = (AppiumBy.XPATH, "//android.widget.EditText")
    CHOOSE_SPORT = (
        AppiumBy.XPATH,
        '//android.widget.Button[@content-desc="%s"]' % Texts.CHOOSE_SPORT,
    )
    SPORT_SCROLL_VIEW = (
        AppiumBy.XPATH,
        '//android.widget.ScrollView[@scrollable="true"]',
    )
    FOOTBALL_OPTION = (
        AppiumBy.XPATH,
        '//android.widget.Button[@content-desc="%s"]' % Texts.FOOTBALL_OPTION,
    )
    SELECTED_SPORT = (
        AppiumBy.XPATH,
        '//android.widget.Button[starts-with(@content-desc, "%s")]'
        % Texts.SELECTED_SPORT_PREFIX,
    )
    CATEGORY_DROPDOWN = (
        AppiumBy.XPATH,
        '//android.widget.Button[@content-desc="%s"]' % Texts.CHOOSE_CATEGORY,
    )
    MALE_OPTION = (
        AppiumBy.XPATH,
        '//android.widget.Button[@content-desc="%s"]' % Texts.MALE_OPTION,
    )
    SELECTED_CATEGORY = (
        AppiumBy.XPATH,
        '//android.widget.Button[starts-with(@content-desc, "%s")]'
        % Texts.SELECTED_CATEGORY_PREFIX,
    )
    ADD_PLAYERS = (AppiumBy.ACCESSIBILITY_ID, Texts.ADD_PLAYERS)
    ALL_PLAYERS = (AppiumBy.ACCESSIBILITY_ID, Texts.ALL_PLAYERS)
    PLAYER_OPTIONS = (
        AppiumBy.XPATH,
        '//android.view.View[contains(@content-desc, "%s")]'
        % Texts.PLAYER_SELECTION_MARKER,
    )
    ADD_TO_SQUAD = (AppiumBy.ACCESSIBILITY_ID, Texts.ADD_TO_SQUAD)
    SELECTED_PLAYER_SUMMARY = (
        AppiumBy.XPATH,
        '//android.view.View[contains(@content-desc, "%s")]'
        % Texts.SELECTED_PLAYER_COUNT_MARKER,
    )
    CONTINUE_WITH_SIX_PLAYERS = (
        AppiumBy.XPATH,
        '//android.widget.Button[@content-desc="%s"]'
        % Texts.CONTINUE_WITH_SIX_PLAYERS,
    )
    REVIEW_TEAM = (AppiumBy.ACCESSIBILITY_ID, Texts.REVIEW_TEAM)
    TEAM_CONDITIONS_CHECKBOX = (
        AppiumBy.ACCESSIBILITY_ID,
        Texts.TEAM_CONDITIONS_CHECKBOX,
    )
    CREATE_TEAM_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.CREATE_TEAM_BUTTON)
    MY_TEAMS_TAB = (
        AppiumBy.XPATH,
        '//android.view.View[@content-desc="%s"]' % Texts.MY_TEAMS_TAB,
    )
    TEAM_LIST_SCROLL_VIEW = (
        AppiumBy.XPATH,
        '//android.widget.ScrollView[@scrollable="true"]',
    )
    TEAM_DETAIL_TABS = (
        AppiumBy.XPATH,
        "//android.view.View[@clickable='true' and contains(@content-desc, 'Tab ')]",
    )
    MEMBERS_TAB = (
        AppiumBy.XPATH,
        "//android.view.View[@clickable='true' "
        "and starts-with(@content-desc, 'Members') "
        "and contains(@content-desc, 'Tab ')]",
    )
    FALCONS_TEAM_CARD = (
        AppiumBy.XPATH,
        '//android.view.View[@clickable="true" and contains(@content-desc, "%s")]'
        % Texts.TEAM_NAME,
    )
    EDIT_TEAM_ICON = (AppiumBy.ACCESSIBILITY_ID, Texts.EDIT_TEAM)
    DELETE_TEAM_BUTTON = (
        AppiumBy.XPATH,
        '//android.view.View[@content-desc="%s"]' % Texts.DELETE_TEAM,
    )
    CONFIRM_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.CONFIRM)
    PLAYERS_TO_ADD = 5

    def __init__(self, driver):
        self.driver = driver

    def _profile_icon_at_position(self, driver):
        screen_size = driver.get_window_size()
        target_x = screen_size["width"] * self.PROFILE_ICON_X_RATIO
        target_y = screen_size["height"] * self.PROFILE_ICON_Y_RATIO
        candidates = []

        for element in driver.find_elements(*self.PROFILE_ICON):
            try:
                if not element.is_displayed() or not element.is_enabled():
                    continue
                bounds = element.rect
            except StaleElementReferenceException:
                continue

            center_x = bounds["x"] + bounds["width"] / 2
            center_y = bounds["y"] + bounds["height"] / 2
            if (
                abs(center_x - target_x)
                <= screen_size["width"] * self.PROFILE_ICON_X_TOLERANCE_RATIO
                and abs(center_y - target_y)
                <= screen_size["height"] * self.PROFILE_ICON_Y_TOLERANCE_RATIO
                and bounds["width"]
                <= screen_size["width"] * self.PROFILE_ICON_MAX_WIDTH_RATIO
                and bounds["height"]
                <= screen_size["height"] * self.PROFILE_ICON_MAX_HEIGHT_RATIO
            ):
                candidates.append(
                    (bounds["width"] * bounds["height"], element)
                )

        if not candidates:
            return False
        return min(candidates, key=lambda candidate: candidate[0])[1]

    def open_create_team_flow(self) -> None:
        if self.driver.find_elements(*self.CREATE_ANOTHER_TEAM):
            wait_until(
                self.driver,
                EC.element_to_be_clickable(self.CREATE_ANOTHER_TEAM),
            ).click()
            wait_until(
                self.driver,
                EC.visibility_of_element_located(self.TEAM_NAME_FIELD),
            )
            return

        print("Waiting for the profile icon at its fixed screen position.")
        try:
            profile_icon = wait_until(
                self.driver,
                self._profile_icon_at_position,
            )
            wait_until(
                self.driver,
                EC.element_to_be_clickable(profile_icon),
            ).click()
        except TimeoutException:
            print("Timed out waiting for the profile icon at its fixed position.")
            raise
        except WebDriverException as error:
            print(f"Failed to click the profile icon: {error}")
            raise
        print("Clicked the profile icon at its fixed screen position.")

        for locator in (self.MY_TEAMS, self.CREATE_TEAM):
            wait_until(self.driver, EC.visibility_of_element_located(locator))
            wait_until(self.driver, EC.element_to_be_clickable(locator)).click()
            if locator == self.MY_TEAMS:
                print("My Teams: Clicked the My Teams navigation item.")
                try:
                    print("My Teams: Waiting for the page to finish loading.")
                    wait_until(
                        self.driver,
                        EC.visibility_of_element_located(self.MY_TEAMS_TAB),
                    )
                    wait_until(
                        self.driver,
                        EC.presence_of_element_located(self.TEAM_LIST_SCROLL_VIEW),
                    )
                    print("My Teams: Page is loaded; scrolling to the bottom.")
                    self._scroll_team_detail_page("down", "My Teams page")
                    self._scroll_team_detail_page("up", "My Teams page")
                    print("My Teams: Finished scrolling to the top.")
                except WebDriverException as error:
                    print(f"My Teams: Failed to load or scroll the page: {error}")
                    raise

    def enter_team_name(self, team_name: str) -> None:
        team_name_field = wait_until(
            self.driver,
            EC.element_to_be_clickable(self.TEAM_NAME_FIELD),
        )
        team_name_field.click()
        team_name_field = wait_until(
            self.driver,
            EC.element_to_be_clickable(self.TEAM_NAME_FIELD),
        )
        team_name_field.send_keys(team_name)
        wait_until(
            self.driver,
            lambda current_driver: current_driver.find_element(
                *self.TEAM_NAME_FIELD
            ).get_attribute("text")
            == team_name,
        )

    def open_sport_selector(self) -> None:
        self.driver.press_keycode(66)
        wait_until(
            self.driver,
            lambda current_driver: not current_driver.is_keyboard_shown(),
        )
        self.driver.execute_script(
            "mobile: scrollGesture",
            {
                "left": 100,
                "top": 760,
                "width": 880,
                "height": 1000,
                "direction": "down",
                "percent": 0.8,
            },
        )
        wait_until(self.driver, EC.visibility_of_element_located(self.CHOOSE_SPORT))
        wait_until(self.driver, EC.element_to_be_clickable(self.CHOOSE_SPORT)).click()

    def select_football(self) -> None:
        wait_until(
            self.driver,
            EC.presence_of_element_located(self.SPORT_SCROLL_VIEW),
        )
        while not any(
            option.is_displayed()
            for option in self.driver.find_elements(*self.FOOTBALL_OPTION)
        ):
            sport_list = wait_until(
                self.driver,
                EC.presence_of_element_located(self.SPORT_SCROLL_VIEW),
            )
            can_scroll_more = self.driver.execute_script(
                "mobile: scrollGesture",
                {
                    "elementId": sport_list.id,
                    "direction": "down",
                    "percent": 0.8,
                },
            )
            if not can_scroll_more:
                raise AssertionError(Texts.FOOTBALL_NOT_FOUND)

        wait_until(
            self.driver,
            EC.visibility_of_element_located(self.FOOTBALL_OPTION),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.FOOTBALL_OPTION),
        ).click()
        wait_until(
            self.driver,
            EC.visibility_of_element_located(self.SELECTED_SPORT),
        )

    def select_male_category(self) -> None:
        wait_until(
            self.driver,
            EC.visibility_of_element_located(self.CATEGORY_DROPDOWN),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.CATEGORY_DROPDOWN),
        ).click()
        wait_until(
            self.driver,
            EC.visibility_of_element_located(self.MALE_OPTION),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.MALE_OPTION),
        ).click()
        wait_until(
            self.driver,
            EC.visibility_of_element_located(self.SELECTED_CATEGORY),
        )

    def _player_identity(self, description: str) -> str:
        identity_line = next(
            (
                line.strip()
                for line in description.splitlines()
                if Texts.PLAYER_IDENTITY_SEPARATOR in line
            ),
            "",
        )
        return (identity_line or description).casefold()

    def _first_available_player(self, selected_identities: set[str]):
        for player in self.driver.find_elements(*self.PLAYER_OPTIONS):
            try:
                description = player.get_attribute("content-desc") or ""
                if (
                    description
                    and self._player_identity(description) not in selected_identities
                    and player.is_displayed()
                    and player.is_enabled()
                ):
                    return player
            except StaleElementReferenceException:
                continue
        return False

    def _selected_player_count(self, driver):
        for summary in driver.find_elements(*self.SELECTED_PLAYER_SUMMARY):
            description = summary.get_attribute("content-desc") or ""
            match = re.search(
                r"(?m)^\s*(\d+)\s+"
                + re.escape(Texts.SELECTED_PLAYER_COUNT_MARKER)
                + r"\s*$",
                description,
            )
            if match:
                return int(match.group(1))
        return False

    def add_players_to_squad(self) -> int:
        selected_player_identities = set()
        previous_selected_count = None
        for player_index in range(self.PLAYERS_TO_ADD):
            picker_button = self.ADD_PLAYERS if player_index == 0 else self.ALL_PLAYERS
            wait_until(
                self.driver,
                EC.visibility_of_element_located(picker_button),
            )
            wait_until(
                self.driver,
                EC.element_to_be_clickable(picker_button),
            ).click()
            wait_until(
                self.driver,
                EC.presence_of_element_located(self.PLAYER_OPTIONS),
            )

            player = wait_until(
                self.driver,
                lambda _: self._first_available_player(
                    selected_player_identities
                ),
            )
            player_description = player.get_attribute("content-desc") or ""
            player_identity = self._player_identity(player_description)
            if (
                not player_description
                or player_identity in selected_player_identities
            ):
                raise AssertionError(Texts.DIFFERENT_PLAYER_NOT_SELECTED)

            wait_until(self.driver, EC.element_to_be_clickable(player)).click()
            wait_until(
                self.driver,
                EC.visibility_of_element_located(self.ADD_TO_SQUAD),
            )
            wait_until(
                self.driver,
                EC.element_to_be_clickable(self.ADD_TO_SQUAD),
            ).click()

            selected_count = wait_until(
                self.driver,
                self._selected_player_count,
            )
            if (
                previous_selected_count is not None
                and selected_count != previous_selected_count + 1
            ):
                raise AssertionError(Texts.SELECTED_PLAYER_COUNT_NOT_INCREMENTED)
            previous_selected_count = selected_count
            selected_player_identities.add(player_identity)

        return len(selected_player_identities)

    def continue_to_review(self) -> None:
        wait_until(
            self.driver,
            EC.visibility_of_element_located(self.CONTINUE_WITH_SIX_PLAYERS),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.CONTINUE_WITH_SIX_PLAYERS),
        ).click()
        wait_until(self.driver, EC.visibility_of_element_located(self.REVIEW_TEAM))
        wait_until(self.driver, EC.element_to_be_clickable(self.REVIEW_TEAM)).click()

    def accept_team_conditions(self) -> None:
        wait_until(
            self.driver,
            EC.visibility_of_element_located(self.TEAM_CONDITIONS_CHECKBOX),
        )
        conditions_checkbox = wait_until(
            self.driver,
            EC.element_to_be_clickable(self.TEAM_CONDITIONS_CHECKBOX),
        )
        if (conditions_checkbox.get_attribute("checked") or "").casefold() != "true":
            conditions_checkbox.click()
        wait_until(
            self.driver,
            lambda current_driver: (
                current_driver.find_element(
                    *self.TEAM_CONDITIONS_CHECKBOX
                ).get_attribute("checked")
                or ""
            ).casefold()
            == "true",
        )

    def create_team(self) -> None:
        wait_until(
            self.driver,
            EC.visibility_of_element_located(self.CREATE_TEAM_BUTTON),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.CREATE_TEAM_BUTTON),
        ).click()

    def open_my_teams_tab(self) -> None:
        wait_until(self.driver, EC.visibility_of_element_located(self.MY_TEAMS_TAB))
        wait_until(self.driver, EC.element_to_be_clickable(self.MY_TEAMS_TAB)).click()

    def _team_detail_tabs(self):
        tabs_by_description = {}
        for element in self.driver.find_elements(*self.TEAM_DETAIL_TABS):
            try:
                if not element.is_displayed() or not element.is_enabled():
                    continue
                description = (
                    element.get_attribute("content-desc")
                    or element.get_attribute("contentDescription")
                    or ""
                )
                match = re.search(
                    r"(?m)^\s*Tab\s+(\d+)\s+of\s+(\d+)\s*$",
                    description,
                )
                if not match:
                    continue
                name = description.splitlines()[0].strip()
                if name:
                    tabs_by_description[description] = (
                        int(match.group(1)),
                        int(match.group(2)),
                        name,
                        description,
                    )
            except StaleElementReferenceException:
                continue
        return sorted(
            tabs_by_description.values(),
            key=lambda tab: tab[0],
        )

    def _team_tab_loaded(self, driver, description, previous_page_source):
        for element in driver.find_elements(*self.TEAM_DETAIL_TABS):
            try:
                current_description = (
                    element.get_attribute("content-desc")
                    or element.get_attribute("contentDescription")
                    or ""
                )
                if (
                    current_description == description
                    and (element.get_attribute("selected") or "").casefold()
                    == "true"
                ):
                    return True
            except StaleElementReferenceException:
                continue
        return driver.page_source != previous_page_source

    def _click_team_detail_tab(self, locator, name):
        print(f"My Teams: Waiting to open the {name} tab.")
        tab = wait_until(
            self.driver,
            EC.element_to_be_clickable(locator),
        )
        description = (
            tab.get_attribute("content-desc")
            or tab.get_attribute("contentDescription")
            or ""
        )
        previous_page_source = self.driver.page_source
        tab.click()
        wait_until(
            self.driver,
            lambda driver: self._team_tab_loaded(
                driver,
                description,
                previous_page_source,
            ),
        )
        print(f"My Teams: The {name} tab is loaded.")

    def _scroll_team_detail_page(self, direction, name):
        window_size = self.driver.get_window_size()
        gesture = {
            "left": int(window_size["width"] * 0.05),
            "top": int(window_size["height"] * 0.25),
            "width": int(window_size["width"] * 0.90),
            "height": int(window_size["height"] * 0.65),
            "direction": direction,
            "percent": 0.8,
        }
        print(f"My Teams: Scrolling the {name} tab {direction}.")
        for _ in range(40):
            can_scroll_more = self.driver.execute_script(
                "mobile: scrollGesture",
                gesture,
            )
            if not can_scroll_more:
                print(f"My Teams: Finished scrolling the {name} tab {direction}.")
                return
        raise TimeoutException(
            f"My Teams: The {name} tab did not reach its {direction} boundary."
        )

    def _visit_team_detail_tabs(self):
        visited_tab_names = set()
        try:
            self._click_team_detail_tab(self.MEMBERS_TAB, "Members")
            visited_tab_names.add("members")
            self._scroll_team_detail_page("down", "Members")
            self._scroll_team_detail_page("up", "Members")

            while True:
                tabs = self._team_detail_tabs()
                if not tabs:
                    raise TimeoutException(
                        "My Teams: No team detail tabs were discovered."
                    )
                expected_tab_count = max(tab[1] for tab in tabs)
                next_tab = next(
                    (
                        tab
                        for tab in tabs
                        if tab[2].casefold() not in visited_tab_names
                    ),
                    None,
                )
                if next_tab is None:
                    if len(visited_tab_names) < expected_tab_count:
                        raise TimeoutException(
                            "My Teams: Only "
                            f"{len(visited_tab_names)} of "
                            f"{expected_tab_count} team detail tabs were visited."
                        )
                    break

                _, _, name, description = next_tab
                self._click_team_detail_tab(
                    (AppiumBy.ACCESSIBILITY_ID, description),
                    name,
                )
                visited_tab_names.add(name.casefold())
                self._scroll_team_detail_page("down", name)
                self._scroll_team_detail_page("up", name)

            print("My Teams: All team detail tabs have been visited.")
        except WebDriverException as error:
            print(f"My Teams: Failed while visiting team detail tabs: {error}")
            raise

    def delete_falcons_team(self) -> None:
        scroll_view = wait_until(
            self.driver,
            EC.presence_of_element_located(self.TEAM_LIST_SCROLL_VIEW),
        )
        while True:
            visible_team = next(
                (
                    team
                    for team in self.driver.find_elements(
                        *self.FALCONS_TEAM_CARD
                    )
                    if team.is_displayed() and team.is_enabled()
                ),
                None,
            )
            if visible_team:
                break

            can_scroll_more = self.driver.execute_script(
                "mobile: scrollGesture",
                {
                    "elementId": scroll_view.id,
                    "direction": "down",
                    "percent": 0.65,
                },
            )
            if not can_scroll_more:
                raise TimeoutException(Texts.TEAM_NOT_FOUND)

        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.FALCONS_TEAM_CARD),
        ).click()
        self._visit_team_detail_tabs()
        wait_until(
            self.driver,
            EC.visibility_of_element_located(self.EDIT_TEAM_ICON),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.EDIT_TEAM_ICON),
        ).click()
        wait_until(
            self.driver,
            EC.visibility_of_element_located(self.DELETE_TEAM_BUTTON),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.DELETE_TEAM_BUTTON),
        ).click()
        wait_until(
            self.driver,
            EC.visibility_of_element_located(self.CONFIRM_BUTTON),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.CONFIRM_BUTTON),
        ).click()
        wait_until(
            self.driver,
            EC.invisibility_of_element_located(self.FALCONS_TEAM_CARD),
        )
