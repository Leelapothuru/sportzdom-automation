from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.support import expected_conditions as EC

from utils.my_favoutite_texts import MyFavoutiteTexts as Texts
from utils.waits import wait_until


class MyFavoutitePage:
    PROFILE_ICON = (AppiumBy.XPATH, Texts.PROFILE_ICON_XPATH)
    MY_FAVOURITES = (AppiumBy.ACCESSIBILITY_ID, Texts.MY_FAVOURITES)
    MY_FAVOURITES_PAGE = (AppiumBy.XPATH, Texts.FAVOURITES_PAGE_XPATH)
    ALL_SPORTS_TAB = (AppiumBy.XPATH, Texts.ALL_SPORTS_TAB_XPATH)
    TEAM_TAB = (AppiumBy.ACCESSIBILITY_ID, Texts.TEAM_TAB)
    ALL_TAB = (AppiumBy.ACCESSIBILITY_ID, Texts.ALL_TAB)
    BADMINTON = (AppiumBy.ACCESSIBILITY_ID, Texts.BADMINTON)
    RUNNING = (AppiumBy.ACCESSIBILITY_ID, Texts.RUNNING)
    SEARCH_BAR = (AppiumBy.XPATH, Texts.SEARCH_BAR_XPATH)
    FOOTBALL = (AppiumBy.ACCESSIBILITY_ID, Texts.FOOTBALL)
    FAVOURITES_TAB = (AppiumBy.XPATH, Texts.FAVOURITES_TAB_XPATH)
    SPORT_CARDS = (AppiumBy.XPATH, Texts.SPORT_CARDS_XPATH)
    SCROLL_SPORT_CARDS = (
        AppiumBy.XPATH,
        Texts.SCROLL_SPORT_CARDS_XPATH,
    )
    SPORT_SCROLL_VIEW = (
        AppiumBy.XPATH,
        Texts.SPORT_SCROLL_VIEW_XPATH,
    )
    CATEGORY_TABS = (AppiumBy.XPATH, Texts.CATEGORY_TABS_XPATH)

    def __init__(self, driver):
        self.driver = driver

    def open_favourites_from_home(self):
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.PROFILE_ICON),
        ).click()

        wait_until(
            self.driver,
            EC.visibility_of_element_located(self.MY_FAVOURITES),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.MY_FAVOURITES),
        ).click()

        wait_until(
            self.driver,
            EC.visibility_of_element_located(self.MY_FAVOURITES_PAGE),
        )

    def click_favourites_tab(self):
        print(Texts.WAITING_FOR_FAVOURITES_TAB)
        try:
            favourites_tab = wait_until(
                self.driver,
                EC.element_to_be_clickable(self.FAVOURITES_TAB),
            )
            favourites_tab.click()
            print(Texts.CLICKED_FAVOURITES_TAB)

            wait_until(
                self.driver,
                lambda current_driver: (
                    current_driver.find_element(*self.FAVOURITES_TAB)
                    .get_attribute("selected")
                    == "true"
                ),
            )
            wait_until(
                self.driver,
                EC.visibility_of_element_located(self.MY_FAVOURITES_PAGE),
            )
            print(Texts.FAVOURITES_PAGE_LOADED)
        except TimeoutException as error:
            raise TimeoutException(Texts.FAVOURITES_TAB_NOT_READY) from error
        except WebDriverException as error:
            raise RuntimeError(Texts.FAVOURITES_TAB_CLICK_FAILED) from error

    def process_favourite_sports(self):
        processed_sports = set()

        while True:
            sport_card = None
            sport_key = None
            visible_cards = self._visible_sport_cards()
            available_sports = [
                card_key
                for card in visible_cards
                if (card_key := self._sport_key(card)) is not None
                and card_key not in processed_sports
            ]
            if available_sports:
                print(
                    Texts.AVAILABLE_FAVOURITE_SPORTS.format(
                        ", ".join(available_sports)
                    )
                )

            for card in visible_cards:
                card_key = self._sport_key(card)
                if card_key is not None and card_key not in processed_sports:
                    sport_card = card
                    sport_key = card_key
                    break

            if sport_card is not None:
                previous_page_source = self.driver.page_source
                try:
                    wait_until(
                        self.driver,
                        EC.element_to_be_clickable(sport_card),
                    )
                    print(Texts.OPENING_FAVOURITE_SPORT.format(sport_key))
                    sport_card.click()
                except StaleElementReferenceException:
                    continue
                except TimeoutException as error:
                    raise TimeoutException(
                        Texts.FAVOURITE_SPORT_NOT_CLICKABLE.format(sport_key)
                    ) from error
                except WebDriverException as error:
                    raise RuntimeError(
                        Texts.FAVOURITE_SPORT_CLICK_FAILED.format(sport_key)
                    ) from error
                processed_sports.add(sport_key)
                self._wait_for_screen_change(previous_page_source)
                continue

            if not self._scroll_sport_list():
                print(Texts.NO_ADDITIONAL_FAVOURITE_SPORTS)
                break

    def open_all_sports_tab(self):
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.ALL_SPORTS_TAB),
        ).click()

    def select_team_tab(self):
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.TEAM_TAB),
        ).click()
        wait_until(
            self.driver,
            lambda current_driver: (
                current_driver.find_element(*self.TEAM_TAB)
                .get_attribute("selected")
                == "true"
            ),
        )

    def process_category_tabs(self):
        current_tab = self._selected_category_tab()
        if current_tab is None:
            raise RuntimeError(Texts.NO_SELECTED_CATEGORY_TAB)

        while True:
            next_tab = self._next_category_tab(current_tab)
            if next_tab is None:
                return

            tab_key = self._tab_key(next_tab)
            if tab_key is None:
                continue

            next_tab.click()
            self._wait_for_selected_category_tab(tab_key)
            self.scroll_to_edge("down")
            self.scroll_to_edge("up")

            current_tab = self._selected_category_tab()
            if current_tab is None:
                raise RuntimeError(Texts.SELECTED_CATEGORY_TAB_LOST)

    def process_category_tabs_left(self):
        current_tab = self._selected_category_tab()
        if current_tab is None:
            raise RuntimeError(Texts.NO_SELECTED_CATEGORY_TAB)

        while True:
            previous_tab = self._previous_category_tab(current_tab)
            if previous_tab is None:
                return

            tab_key = self._tab_key(previous_tab)
            if tab_key is None:
                continue

            previous_tab.click()
            self._wait_for_selected_category_tab(tab_key)
            self.scroll_to_edge("down")
            self.scroll_to_edge("up")

            current_tab = self._selected_category_tab()
            if current_tab is None:
                raise RuntimeError(Texts.SELECTED_CATEGORY_TAB_LOST)

    def scroll_to_edge(self, direction):
        unchanged_scrolls = 0
        while True:
            previous_page_source = self.driver.page_source
            scroll_views = self.driver.find_elements(*self.SPORT_SCROLL_VIEW)
            if scroll_views:
                gesture = {
                    "elementId": scroll_views[0].id,
                    "direction": direction,
                    "percent": 0.65,
                }
            else:
                window_size = self.driver.get_window_size()
                gesture = {
                    "left": int(window_size["width"] * 0.05),
                    "top": int(window_size["height"] * 0.35),
                    "width": int(window_size["width"] * 0.90),
                    "height": int(window_size["height"] * 0.55),
                    "direction": direction,
                    "percent": 0.65,
                }

            self.driver.execute_script("mobile: scrollGesture", gesture)
            try:
                wait_until(
                    self.driver,
                    lambda current_driver: (
                        current_driver.page_source != previous_page_source
                    ),
                    timeout=3,
                )
            except TimeoutException:
                unchanged_scrolls += 1
                if unchanged_scrolls >= 2:
                    return
                continue

            unchanged_scrolls = 0

    def scroll_all_sports_to_bottom_and_back_to_top(self):
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.ALL_TAB),
        ).click()
        wait_until(
            self.driver,
            lambda current_driver: (
                current_driver.find_element(*self.ALL_TAB)
                .get_attribute("selected")
                == "true"
            ),
        )

        visible_sports = self._scroll_visible_sport_cards()
        if not visible_sports:
            raise AssertionError(Texts.NO_SPORTS_UNDER_ALL_TAB)

        initial_top_card_rect = visible_sports[0].rect
        down_scrolls = self._scroll_to_edge_from_scroll("down")
        up_scrolls = self._scroll_to_edge_from_scroll("up")

        top_card = self._scroll_visible_sport_cards()[0]
        top_delta = abs(top_card.rect["y"] - initial_top_card_rect["y"])
        return len(visible_sports), down_scrolls, up_scrolls, top_delta

    def continue_scroll_workflow(self):
        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.BADMINTON),
        ).click()

        running = self._scroll_until_visible(self.RUNNING)
        running.click()

        search_bar = wait_until(
            self.driver,
            lambda current_driver: self._visible_element(
                current_driver,
                self.SEARCH_BAR,
            ),
        )
        search_bar.click()
        search_bar.send_keys(Texts.SEARCH_TEXT)

        self.driver.execute_script(
            "mobile: performEditorAction",
            {"action": Texts.EDITOR_ACTION},
        )
        wait_until(
            self.driver,
            lambda current_driver: not current_driver.is_keyboard_shown(),
        )

        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.FOOTBALL),
        ).click()

        wait_until(
            self.driver,
            EC.element_to_be_clickable(self.FAVOURITES_TAB),
        ).click()

    def _visible_sport_cards(self):
        window_height = self.driver.get_window_size()["height"]
        visible_cards = []

        for card in self.driver.find_elements(*self.SPORT_CARDS):
            try:
                rect = card.rect
                if (
                    card.is_displayed()
                    and card.is_enabled()
                    and rect["y"] < window_height
                    and rect["y"] + rect["height"] > 0
                ):
                    visible_cards.append(card)
            except StaleElementReferenceException:
                continue

        return visible_cards

    def _scroll_visible_sport_cards(self):
        window_height = self.driver.get_window_size()["height"]
        cards = []

        for card in self.driver.find_elements(*self.SCROLL_SPORT_CARDS):
            rect = card.rect
            if (
                card.is_displayed()
                and card.is_enabled()
                and rect["y"] < window_height
                and rect["y"] + rect["height"] > 0
            ):
                cards.append(card)

        return cards

    def _sport_key(self, card):
        try:
            return card.get_attribute("contentDescription") or card.id
        except StaleElementReferenceException:
            return None

    def _wait_for_screen_change(self, previous_page_source):
        wait_until(
            self.driver,
            EC.visibility_of_element_located(self.MY_FAVOURITES_PAGE),
        )
        wait_until(
            self.driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )

    def _scroll_sport_list(self):
        previous_page_source = self.driver.page_source
        scroll_views = self.driver.find_elements(*self.SPORT_SCROLL_VIEW)
        if scroll_views:
            gesture = {
                "elementId": scroll_views[0].id,
                "direction": "down",
                "percent": 0.65,
            }
        else:
            window_size = self.driver.get_window_size()
            gesture = {
                "left": int(window_size["width"] * 0.05),
                "top": int(window_size["height"] * 0.35),
                "width": int(window_size["width"] * 0.90),
                "height": int(window_size["height"] * 0.55),
                "direction": "down",
                "percent": 0.65,
            }
        self.driver.execute_script("mobile: scrollGesture", gesture)

        try:
            wait_until(
                self.driver,
                lambda current_driver: (
                    current_driver.page_source != previous_page_source
                ),
                timeout=3,
            )
        except TimeoutException:
            return False
        return True

    def _category_tabs(self):
        tabs = []
        for tab in self.driver.find_elements(*self.CATEGORY_TABS):
            try:
                if tab.is_displayed() and tab.is_enabled():
                    tabs.append(tab)
            except StaleElementReferenceException:
                continue
        return tabs

    def _selected_category_tab(self):
        for tab in self._category_tabs():
            try:
                if tab.get_attribute("selected") == "true":
                    return tab
            except StaleElementReferenceException:
                continue
        return None

    def _tab_key(self, tab):
        try:
            return tab.get_attribute("contentDescription") or tab.id
        except StaleElementReferenceException:
            return None

    def _next_category_tab(self, current_tab):
        current_rect = current_tab.rect
        candidates = []

        for tab in self._category_tabs():
            try:
                tab_rect = tab.rect
                if tab_rect["x"] > current_rect["x"]:
                    candidates.append((tab_rect["x"], tab))
            except StaleElementReferenceException:
                continue

        if not candidates:
            return None
        return min(candidates, key=lambda item: item[0])[1]

    def _previous_category_tab(self, current_tab):
        current_rect = current_tab.rect
        candidates = []

        for tab in self._category_tabs():
            try:
                tab_rect = tab.rect
                if tab_rect["x"] < current_rect["x"]:
                    candidates.append((tab_rect["x"], tab))
            except StaleElementReferenceException:
                continue

        if not candidates:
            return None
        return max(candidates, key=lambda item: item[0])[1]

    def _wait_for_selected_category_tab(self, tab_key):
        wait_until(
            self.driver,
            lambda current_driver: any(
                self._tab_key(tab) == tab_key
                and tab.get_attribute("selected") == "true"
                for tab in self._category_tabs()
            ),
        )

    def _scroll_to_edge_from_scroll(self, direction):
        unchanged_scrolls = 0
        changed_scrolls = 0

        while True:
            previous_page_source = self.driver.page_source
            scroll_views = self.driver.find_elements(*self.SPORT_SCROLL_VIEW)
            if scroll_views:
                scroll_rect = scroll_views[0].rect
                gesture = {
                    "left": int(scroll_rect["x"] + scroll_rect["width"] * 0.05),
                    "top": int(scroll_rect["y"] + scroll_rect["height"] * 0.20),
                    "width": int(scroll_rect["width"] * 0.90),
                    "height": int(scroll_rect["height"] * 0.60),
                    "direction": direction,
                    "percent": 0.65,
                    "speed": 300,
                }
            else:
                window_size = self.driver.get_window_size()
                gesture = {
                    "left": int(window_size["width"] * 0.05),
                    "top": int(window_size["height"] * 0.35),
                    "width": int(window_size["width"] * 0.90),
                    "height": int(window_size["height"] * 0.55),
                    "direction": direction,
                    "percent": 0.65,
                    "speed": 300,
                }

            self.driver.execute_script("mobile: scrollGesture", gesture)
            try:
                wait_until(
                    self.driver,
                    lambda current_driver: (
                        current_driver.page_source != previous_page_source
                    ),
                    timeout=3,
                )
            except TimeoutException:
                unchanged_scrolls += 1
                if unchanged_scrolls >= 2:
                    return changed_scrolls
                continue

            unchanged_scrolls = 0
            changed_scrolls += 1

    def _scroll_until_visible(self, locator):
        while True:
            matches = self.driver.find_elements(*locator)
            for element in matches:
                if element.is_displayed() and element.is_enabled():
                    return element

            previous_page_source = self.driver.page_source
            scroll_views = self.driver.find_elements(*self.SPORT_SCROLL_VIEW)
            if scroll_views:
                scroll_rect = scroll_views[0].rect
                gesture = {
                    "left": int(scroll_rect["x"] + scroll_rect["width"] * 0.05),
                    "top": int(scroll_rect["y"] + scroll_rect["height"] * 0.20),
                    "width": int(scroll_rect["width"] * 0.90),
                    "height": int(scroll_rect["height"] * 0.60),
                    "direction": "down",
                    "percent": 0.65,
                    "speed": 300,
                }
            else:
                window_size = self.driver.get_window_size()
                gesture = {
                    "left": int(window_size["width"] * 0.05),
                    "top": int(window_size["height"] * 0.35),
                    "width": int(window_size["width"] * 0.90),
                    "height": int(window_size["height"] * 0.55),
                    "direction": "down",
                    "percent": 0.65,
                    "speed": 300,
                }

            self.driver.execute_script("mobile: scrollGesture", gesture)
            try:
                wait_until(
                    self.driver,
                    lambda current_driver: (
                        current_driver.page_source != previous_page_source
                    ),
                    timeout=3,
                )
            except TimeoutException as error:
                raise TimeoutException(Texts.RUNNING_NOT_VISIBLE) from error

    def _visible_element(self, driver, locator):
        try:
            element = driver.find_element(*locator)
            return element if element.is_displayed() else False
        except WebDriverException:
            return False
