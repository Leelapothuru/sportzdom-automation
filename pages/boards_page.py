import time

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.support import expected_conditions as EC

from utils.boards_texts import BoardsTexts as Texts
from utils.configuration import AppiumConfiguration
from utils.waits import wait_until


class BoardsPage:
    BOARDS_NAVIGATION_BUTTON = (
        AppiumBy.XPATH,
        '//android.widget.Button[@content-desc="%s"]'
        % Texts.BOARDS_NAVIGATION_LABEL,
    )
    BOARDS_SCREEN_INDICATOR = (
        AppiumBy.XPATH,
        '//android.view.View[@content-desc="%s"]'
        % Texts.BOARDS_SCREEN_INDICATOR,
    )
    CLEAR_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.CLEAR)
    SPORT_FILTER = (AppiumBy.ACCESSIBILITY_ID, Texts.SPORT)
    SPORT_LIST = (AppiumBy.XPATH, '//android.widget.ScrollView[@scrollable="true"]')
    SPORT_OPTIONS = (
        AppiumBy.XPATH,
        '//android.widget.ScrollView[@scrollable="true"]'
        '//android.widget.Button[@clickable="true" and @content-desc!="%s"]'
        % Texts.ALL_SPORTS,
    )
    SPORT_LIST_SCRIM = (AppiumBy.ACCESSIBILITY_ID, Texts.SCRIM)
    LOCATION_FILTER = (AppiumBy.ACCESSIBILITY_ID, Texts.LOCATION)
    LOCATION_LIST = (AppiumBy.XPATH, '//android.widget.ScrollView[@scrollable="true"]')
    LOCATION_OPTIONS = (
        AppiumBy.XPATH,
        '//android.widget.ScrollView[@scrollable="true"]'
        '//*[@clickable="true" and @content-desc]',
    )
    LOCATION_LIST_SCRIM = (AppiumBy.ACCESSIBILITY_ID, Texts.SCRIM)
    FIRST_LOCATION_OPTION = (
        AppiumBy.XPATH,
        '//android.view.View[@content-desc="%s"]' % Texts.FIRST_LOCATION,
    )
    SECOND_LOCATION_OPTION = (
        AppiumBy.XPATH,
        '//android.view.View[@content-desc="%s"]' % Texts.SECOND_LOCATION,
    )
    LOCATION_DROPDOWN = (AppiumBy.ACCESSIBILITY_ID, Texts.LOCATION)
    FOOTBALL_OPTION = (AppiumBy.ACCESSIBILITY_ID, Texts.FOOTBALL)
    ANDHRA_PRADESH_OPTION = (AppiumBy.ACCESSIBILITY_ID, Texts.ANDHRA_PRADESH)
    ANDHRA_PRADESH_YOUR_STATE_OPTION = (
        AppiumBy.ACCESSIBILITY_ID,
        Texts.ANDHRA_PRADESH_YOUR_STATE,
    )
    WEEK_TAB = (AppiumBy.ACCESSIBILITY_ID, Texts.WEEK)
    SEASON_TAB = (AppiumBy.ACCESSIBILITY_ID, Texts.SEASON)

    SCROLL_PAUSE_SECONDS = 0.25
    SCROLL_PERCENT = 0.25
    SPORT_LIST_SCROLL_PERCENT = 0.8
    LOCATION_LIST_SCROLL_PERCENT = 0.4

    def __init__(self, driver):
        self.driver = driver
        self.timeout = AppiumConfiguration.from_env().wait_timeout

    def _wait(self, condition):
        return wait_until(self.driver, condition, self.timeout)

    def _click(self, locator):
        return self._wait(EC.element_to_be_clickable(locator))

    def _click_when_ready(self, locator) -> None:
        def click_fresh_element(current_driver):
            try:
                element = EC.element_to_be_clickable(locator)(current_driver)
                if element:
                    element.click()
                    return True
            except StaleElementReferenceException:
                return False
            return False

        self._wait(click_fresh_element)

    def open(self) -> None:
        self._click_when_ready(self.BOARDS_NAVIGATION_BUTTON)
        boards_indicator = self._wait(
            EC.visibility_of_element_located(self.BOARDS_SCREEN_INDICATOR)
        )
        assert boards_indicator.is_displayed(), Texts.BOARD_SCREEN_NOT_LOADED

    def run_automation_flow(self) -> None:
        self.open()
        self._scroll_to_edge("down")
        self._scroll_to_edge("up")
        self.select_sports_and_scroll()
        self._click_when_ready(self.CLEAR_BUTTON)
        self.run_location_flow()

    def _scroll_to_edge(self, direction: str) -> None:
        window_size = self.driver.get_window_size()
        scroll_area = {
            "left": int(window_size["width"] * 0.05),
            "top": int(window_size["height"] * 0.20),
            "width": int(window_size["width"] * 0.90),
            "height": int(window_size["height"] * 0.60),
            "direction": direction,
            "percent": self.SCROLL_PERCENT,
        }

        while True:
            can_scroll_more = self.driver.execute_script(
                "mobile: scrollGesture",
                scroll_area,
            )
            if not isinstance(can_scroll_more, bool):
                raise RuntimeError(Texts.SCROLL_RESULT_UNAVAILABLE)
            time.sleep(self.SCROLL_PAUSE_SECONDS)
            if not can_scroll_more:
                return

    def _visible_sport_names(self) -> list[str]:
        return [
            name
            for option in self.driver.find_elements(*self.SPORT_OPTIONS)
            if (name := (option.get_attribute("content-desc") or "").strip())
        ]

    def _scroll_sport_list(
        self,
        direction: str,
    ) -> tuple[bool, list[str]]:
        scroll_view = self._wait(
            EC.presence_of_element_located(self.SPORT_LIST)
        )
        can_scroll_more = self.driver.execute_script(
            "mobile: scrollGesture",
            {
                "elementId": scroll_view.id,
                "direction": direction,
                "percent": self.SPORT_LIST_SCROLL_PERCENT,
            },
        )
        if not isinstance(can_scroll_more, bool):
            raise RuntimeError(Texts.SPORT_SCROLL_RESULT_UNAVAILABLE)

        time.sleep(self.SCROLL_PAUSE_SECONDS)
        return can_scroll_more, self._visible_sport_names()

    def _scroll_sport_list_to_top(self) -> None:
        while True:
            visible_names = self._visible_sport_names()
            can_scroll_more, next_visible_names = self._scroll_sport_list("up")
            if not can_scroll_more or next_visible_names == visible_names:
                return

    def _discover_available_sports(self) -> list[str]:
        self._wait(EC.presence_of_element_located(self.SPORT_LIST_SCRIM))
        self._wait(EC.presence_of_element_located(self.SPORT_LIST))

        sport_names = []
        while True:
            visible_names = self._visible_sport_names()
            for sport_name in visible_names:
                if sport_name not in sport_names:
                    sport_names.append(sport_name)

            can_scroll_more, next_visible_names = self._scroll_sport_list("down")
            for sport_name in next_visible_names:
                if sport_name not in sport_names:
                    sport_names.append(sport_name)
            if not can_scroll_more or next_visible_names == visible_names:
                break

        self._scroll_sport_list_to_top()
        if not sport_names:
            raise AssertionError(Texts.NO_SPORTS_FOUND)
        return sport_names

    def _scroll_to_sport(self, sport_name: str):
        escaped_name = sport_name.replace("\\", "\\\\").replace('"', '\\"')
        locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            "new UiScrollable(new UiSelector().scrollable(true))"
            f'.scrollIntoView(new UiSelector().description("{escaped_name}"))',
        )
        return self.driver.find_element(*locator)

    def select_sports_and_scroll(self) -> set[str]:
        self._click_when_ready(self.SPORT_FILTER)
        sport_names = self._discover_available_sports()
        selected_sports = set()

        for sport_name in sport_names:
            if sport_name in selected_sports:
                continue

            sport_option = self._scroll_to_sport(sport_name)
            self._wait(EC.element_to_be_clickable(sport_option)).click()
            self._wait(EC.invisibility_of_element_located(self.SPORT_LIST_SCRIM))

            selected_filter = (AppiumBy.ACCESSIBILITY_ID, sport_name)
            selected_element = self._wait(
                EC.visibility_of_element_located(selected_filter)
            )
            assert selected_element.is_displayed(), (
                Texts.SPORT_FILTER_NOT_UPDATED.format(sport_name)
            )
            selected_sports.add(sport_name)

            if len(selected_sports) < len(sport_names):
                self._click_when_ready(selected_filter)
                self._wait(EC.presence_of_element_located(self.SPORT_LIST_SCRIM))
                self._wait(EC.presence_of_element_located(self.SPORT_LIST))

        self._scroll_to_edge("down")
        self._scroll_to_edge("up")

        assert selected_sports == set(sport_names), Texts.ALL_SPORTS_NOT_SELECTED
        return selected_sports

    def _visible_location_names(self) -> list[str]:
        try:
            names = []
            for option in self.driver.find_elements(*self.LOCATION_OPTIONS):
                if not option.is_displayed():
                    continue
                name = (option.get_attribute("content-desc") or "").strip()
                if name and name not in names:
                    names.append(name)
            return names
        except StaleElementReferenceException:
            return []

    @staticmethod
    def _state_names(location_names: list[str]) -> list[str]:
        return [
            name
            for name in location_names
            if name != Texts.ANYWHERE
            and not name.endswith(Texts.YOUR_STATE_SUFFIX)
        ]

    @staticmethod
    def _remember_states(
        known_states: list[str],
        visible_states: list[str],
    ) -> None:
        for state_name in visible_states:
            if state_name not in known_states:
                known_states.append(state_name)

    def _scroll_location_list(self) -> tuple[bool, list[str]]:
        scroll_view = self._wait(
            EC.presence_of_element_located(self.LOCATION_LIST)
        )
        can_scroll_more = self.driver.execute_script(
            "mobile: scrollGesture",
            {
                "elementId": scroll_view.id,
                "direction": "down",
                "percent": self.LOCATION_LIST_SCROLL_PERCENT,
            },
        )
        if not isinstance(can_scroll_more, bool):
            raise RuntimeError(Texts.LOCATION_SCROLL_RESULT_UNAVAILABLE)

        visible_states = self._wait(
            lambda current_driver: self._state_names(
                self._visible_location_names()
            )
        )
        return can_scroll_more, visible_states

    def _ensure_state_visible(
        self,
        state_name: str,
        known_states: list[str],
    ) -> list[str]:
        while True:
            visible_states = self._state_names(self._visible_location_names())
            self._remember_states(known_states, visible_states)
            if state_name in visible_states:
                return visible_states

            can_scroll_more, next_visible_states = self._scroll_location_list()
            self._remember_states(known_states, next_visible_states)
            if state_name in next_visible_states:
                return next_visible_states
            if not can_scroll_more:
                raise AssertionError(
                    Texts.LOCATION_NOT_FOUND.format(state_name)
                )
            if next_visible_states == visible_states:
                raise RuntimeError(
                    Texts.LOCATION_LIST_SCROLL_FAILED.format(state_name)
                )

    def _next_unselected_state(
        self,
        known_states: list[str],
        previously_selected: str,
        selected_states: set[str],
    ) -> str | None:
        if previously_selected not in known_states:
            raise AssertionError(
                Texts.SELECTED_LOCATION_NOT_FOUND.format(previously_selected)
            )

        previous_index = known_states.index(previously_selected)
        return next(
            (
                state_name
                for state_name in known_states[previous_index + 1 :]
                if state_name not in selected_states
            ),
            None,
        )

    def _next_state(
        self,
        previously_selected: str,
        known_states: list[str],
        selected_states: set[str],
    ) -> str | None:
        while True:
            visible_states = self._state_names(self._visible_location_names())
            self._remember_states(known_states, visible_states)
            next_state = self._next_unselected_state(
                known_states,
                previously_selected,
                selected_states,
            )
            if next_state is not None and next_state in visible_states:
                return next_state

            can_scroll_more, next_visible_states = self._scroll_location_list()
            self._remember_states(known_states, next_visible_states)
            next_state = self._next_unselected_state(
                known_states,
                previously_selected,
                selected_states,
            )
            if next_state is not None and next_state in next_visible_states:
                return next_state
            if not can_scroll_more:
                if next_state is not None:
                    raise AssertionError(
                        Texts.NEXT_LOCATION_NOT_VISIBLE.format(
                            next_state,
                            previously_selected,
                        )
                    )
                return None
            if next_visible_states == visible_states:
                raise RuntimeError(
                    Texts.LOCATION_LIST_SCROLL_FAILED.format(
                        previously_selected
                    )
                )

    def _select_location_option(self, location_name: str) -> None:
        if location_name == Texts.FIRST_LOCATION:
            preferred_locator = self.FIRST_LOCATION_OPTION
        elif location_name == Texts.SECOND_LOCATION:
            preferred_locator = self.SECOND_LOCATION_OPTION
        else:
            preferred_locator = None

        if preferred_locator and self.driver.find_elements(*preferred_locator):
            self._click_when_ready(preferred_locator)
            return

        def click_matching_option(current_driver):
            try:
                for option in current_driver.find_elements(*self.LOCATION_OPTIONS):
                    option_name = (option.get_attribute("content-desc") or "").strip()
                    if (
                        option_name == location_name
                        or (
                            location_name == Texts.ANDHRA_PRADESH
                            and option_name == Texts.ANDHRA_PRADESH_YOUR_STATE
                        )
                    ) and option.is_displayed() and option.is_enabled():
                        option.click()
                        return True
            except StaleElementReferenceException:
                return False
            return False

        self._wait(
            lambda current_driver: click_matching_option(current_driver)
        )

    def _is_visible(self, locator) -> bool:
        try:
            return any(
                element.is_displayed()
                for element in self.driver.find_elements(*locator)
            )
        except StaleElementReferenceException:
            return False

    def _open_location_dropdown(
        self,
        previously_selected: str | None = None,
    ) -> list[str]:
        location_elements = self.driver.find_elements(*self.LOCATION_DROPDOWN)
        if any(
            element.is_displayed() and element.is_enabled()
            for element in location_elements
        ):
            dropdown_locator = self.LOCATION_DROPDOWN
        elif previously_selected:
            dropdown_locator = (AppiumBy.ACCESSIBILITY_ID, previously_selected)
        else:
            dropdown_locator = self.LOCATION_DROPDOWN

        self._click_when_ready(dropdown_locator)
        self._wait(EC.presence_of_element_located(self.LOCATION_LIST_SCRIM))
        return self._wait(
            lambda current_driver: self._state_names(
                self._visible_location_names()
            )
        )

    def _ensure_football_visible(self) -> None:
        while not self._is_visible(self.FOOTBALL_OPTION):
            previous_options = self._visible_sport_names()
            scroll_view = self._wait(
                EC.presence_of_element_located(self.SPORT_LIST)
            )
            can_scroll_more = self.driver.execute_script(
                "mobile: scrollGesture",
                {
                    "elementId": scroll_view.id,
                    "direction": "down",
                    "percent": 0.4,
                },
            )
            if not isinstance(can_scroll_more, bool):
                raise RuntimeError(Texts.SPORT_SCROLL_RESULT_UNAVAILABLE)
            if self._is_visible(self.FOOTBALL_OPTION):
                return
            if not can_scroll_more:
                raise AssertionError(Texts.SPORT_NOT_FOUND)

            current_options = self._visible_sport_names()
            if current_options == previous_options:
                raise RuntimeError(Texts.SPORT_SCROLL_FAILED)

    def _click_tab_and_wait_for_refresh(self, locator) -> None:
        previous_page_source = self.driver.page_source
        self._click_when_ready(locator)
        self._wait(
            lambda current_driver: current_driver.page_source
            != previous_page_source
        )
        self._wait(EC.visibility_of_element_located(locator))

    def run_location_flow(self) -> None:
        known_states = self._open_location_dropdown()
        if not known_states:
            raise AssertionError(Texts.NO_LOCATIONS_FOUND)

        selected_states = set()
        last_selected = None
        for state_name in (Texts.FIRST_LOCATION, Texts.SECOND_LOCATION):
            if last_selected is not None:
                self._wait(
                    EC.invisibility_of_element_located(self.LOCATION_LIST_SCRIM)
                )
                visible_states = self._open_location_dropdown(last_selected)
                self._remember_states(known_states, visible_states)

            self._ensure_state_visible(state_name, known_states)
            self._select_location_option(state_name)
            self._wait(EC.invisibility_of_element_located(self.LOCATION_LIST_SCRIM))
            self._wait(
                EC.visibility_of_element_located(
                    (AppiumBy.ACCESSIBILITY_ID, state_name)
                )
            )
            selected_states.add(state_name)
            last_selected = state_name
            self._scroll_to_edge("down")
            self._scroll_to_edge("up")

        while True:
            self._wait(EC.invisibility_of_element_located(self.LOCATION_LIST_SCRIM))
            visible_states = self._open_location_dropdown(last_selected)
            self._remember_states(known_states, visible_states)
            next_state = self._next_state(
                last_selected,
                known_states,
                selected_states,
            )
            if next_state is None:
                break

            self._select_location_option(next_state)
            self._wait(EC.invisibility_of_element_located(self.LOCATION_LIST_SCRIM))
            self._wait(
                EC.visibility_of_element_located(
                    (AppiumBy.ACCESSIBILITY_ID, next_state)
                )
            )
            selected_states.add(next_state)
            last_selected = next_state
            self._scroll_to_edge("down")
            self._scroll_to_edge("up")

        assert selected_states == set(known_states), Texts.ALL_STATES_NOT_SELECTED

        if self._is_visible(self.LOCATION_LIST_SCRIM):
            self.driver.back()
            self._wait(EC.invisibility_of_element_located(self.LOCATION_LIST_SCRIM))

        self._click_when_ready(self.CLEAR_BUTTON)
        self._click_when_ready(self.SPORT_FILTER)
        self._wait(EC.presence_of_element_located(self.SPORT_LIST_SCRIM))
        self._ensure_football_visible()
        self._click_when_ready(self.FOOTBALL_OPTION)
        self._wait(EC.invisibility_of_element_located(self.SPORT_LIST_SCRIM))
        self._wait(EC.visibility_of_element_located(self.FOOTBALL_OPTION))

        self._click_when_ready(self.LOCATION_DROPDOWN)
        self._wait(EC.presence_of_element_located(self.LOCATION_LIST_SCRIM))
        self._wait(
            lambda current_driver: self._state_names(
                self._visible_location_names()
            )
        )
        if self._is_visible(self.ANDHRA_PRADESH_OPTION):
            self._click_when_ready(self.ANDHRA_PRADESH_OPTION)
        else:
            self._select_location_option(Texts.ANDHRA_PRADESH)
        self._wait(EC.invisibility_of_element_located(self.LOCATION_LIST_SCRIM))
        self._wait(
            lambda current_driver: self._is_visible(
                self.ANDHRA_PRADESH_OPTION
            )
            or self._is_visible(self.ANDHRA_PRADESH_YOUR_STATE_OPTION)
        )
        self._scroll_to_edge("down")
        self._scroll_to_edge("up")
        self._click_when_ready(self.CLEAR_BUTTON)

        self._click_tab_and_wait_for_refresh(self.WEEK_TAB)
        self._scroll_to_edge("down")
        self._scroll_to_edge("up")
        self._click_tab_and_wait_for_refresh(self.SEASON_TAB)
        self._scroll_to_edge("down")
        self._scroll_to_edge("up")
