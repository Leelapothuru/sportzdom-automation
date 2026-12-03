from xml.etree import ElementTree as ET

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.officials_texts import OfficialsTexts as Texts


class OfficialsPage:
    MENU_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.MENU_BUTTON)
    OFFICIALS_MENU_ITEM = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        f'new UiSelector().descriptionContains("{Texts.REFEREES_MENU_LABEL}")',
    )
    REFEREES_MENU_OPTION = (
        AppiumBy.XPATH,
        f'//android.view.View[@content-desc="{Texts.REFEREES_MENU_OPTION}"]',
    )
    REFEREES_PAGE = (
        AppiumBy.XPATH,
        '//android.view.View[starts-with(@content-desc, '
        f'"{Texts.REFEREES_PAGE_PREFIX}")]',
    )
    BACK_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.BACK_BUTTON)
    SPORT_FILTER = (AppiumBy.ACCESSIBILITY_ID, Texts.SPORT_FILTER)
    LOCATION_FILTER = (AppiumBy.ACCESSIBILITY_ID, Texts.LOCATION_FILTER)
    GENDER_FILTER = (AppiumBy.ACCESSIBILITY_ID, Texts.GENDER_FILTER)
    CLEAR_FILTERS_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.CLEAR_FILTERS_BUTTON)
    CLEAR_ALL_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.CLEAR_ALL_BUTTON)
    SPORT_FILTER_CHIP = (
        AppiumBy.XPATH,
        f'//android.view.View[@content-desc="{Texts.LOCATION_FILTER}"]'
        '/preceding-sibling::android.view.View[@clickable="true"][1]',
    )
    SPORT_LIST = (AppiumBy.XPATH, '//android.widget.ScrollView[@scrollable="true"]')
    SPORT_OPTIONS = (
        AppiumBy.XPATH,
        '//android.widget.ScrollView[@scrollable="true"]'
        '//android.view.View[@clickable="true" and @content-desc]',
    )
    SPORT_LIST_SCRIM = (
        AppiumBy.ACCESSIBILITY_ID,
        Texts.SCRIM_ACCESSIBILITY_ID,
    )
    ARCHERY_OPTION = (AppiumBy.ACCESSIBILITY_ID, Texts.ARCHERY)
    BADMINTON_OPTION = (AppiumBy.ACCESSIBILITY_ID, Texts.BADMINTON)
    LOCATION_LIST = (AppiumBy.XPATH, '//android.widget.ScrollView[@scrollable="true"]')
    LOCATION_OPTIONS = (
        AppiumBy.XPATH,
        '//android.widget.ScrollView[@scrollable="true"]'
        '//*[@clickable="true" and @content-desc]',
    )
    LOCATION_LIST_SCRIM = (
        AppiumBy.ACCESSIBILITY_ID,
        Texts.SCRIM_ACCESSIBILITY_ID,
    )
    ANDHRA_PRADESH_OPTION = (AppiumBy.ACCESSIBILITY_ID, Texts.ANDHRA_PRADESH)
    MALE_OPTION = (AppiumBy.ACCESSIBILITY_ID, Texts.MALE)
    FEMALE_OPTION = (AppiumBy.ACCESSIBILITY_ID, Texts.FEMALE)
    PAGE_SCROLL_VIEW = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.widget.ScrollView")',
    )
    REFEREE_CARDS = (
        AppiumBy.XPATH,
        '//android.view.View[@clickable="true" and @content-desc]',
    )
    REVIEWS_TAB = (
        AppiumBy.XPATH,
        f'//android.view.View[@content-desc="{Texts.REVIEWS_TAB}"]',
    )
    GALLERY_TAB = (
        AppiumBy.XPATH,
        f'//android.view.View[@content-desc="{Texts.GALLERY_TAB}"]',
    )
    ABOUT_TAB = (
        AppiumBy.XPATH,
        f'//android.view.View[@content-desc="{Texts.ABOUT_TAB}"]',
    )
    WRITE_REVIEW_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.WRITE_REVIEW_BUTTON)
    REVIEW_HEADING_FIELD = (
        AppiumBy.XPATH,
        '//android.widget.FrameLayout[@resource-id="android:id/content"]'
        '/android.widget.FrameLayout/android.widget.FrameLayout/'
        'android.view.View/android.view.View/android.view.View[2]/'
        'android.view.View/android.widget.EditText[1]',
    )
    REVIEW_DESCRIPTION_FIELD = (
        AppiumBy.XPATH,
        f'//android.widget.EditText[@hint="{Texts.REVIEW_FIELD_HINT}"]',
    )
    REVIEW_RATING = (
        AppiumBy.XPATH,
        '//android.widget.FrameLayout[@resource-id="android:id/content"]'
        '/android.widget.FrameLayout/android.widget.FrameLayout/'
        'android.view.View/android.view.View/android.view.View/'
        'android.view.View/android.view.View[5]',
    )
    SUBMIT_REVIEW_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.SUBMIT_BUTTON)
    REVIEW_CONFIRMATION_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.OK_BUTTON)
    SEARCH_FIELD = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.widget.EditText")',
    )
    FEE_FIELD = SEARCH_FIELD
    ADD_FEE_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        f'new UiSelector().descriptionContains("{Texts.ADD_FEE_BUTTON}")',
    )
    EDIT_FEE_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.EDIT_FEE_BUTTON)
    CANCEL_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.CANCEL_BUTTON)
    SAVE_BUTTON = (AppiumBy.ACCESSIBILITY_ID, Texts.SAVE_BUTTON)
    SCROLL_VIEW = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.widget.ScrollView")',
    )
    DEFAULT_TIMEOUT = 20

    def __init__(self, driver, timeout=DEFAULT_TIMEOUT):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def open_from_menu(self):
        self._click(self.MENU_BUTTON)
        self.driver.execute_script(
            "mobile: swipeGesture",
            {
                "left": 40,
                "top": 500,
                "width": 1000,
                "height": 1400,
                "direction": "up",
                "percent": 0.16,
            },
        )
        self._click(self.OFFICIALS_MENU_ITEM)

    def open_referees_from_menu(self):
        if not self.driver.find_elements(*self.REFEREES_PAGE):
            self._click(self.MENU_BUTTON)
            self.driver.execute_script(
                "mobile: swipeGesture",
                {
                    "left": 40,
                    "top": 500,
                    "width": 1000,
                    "height": 1400,
                    "direction": "up",
                    "percent": 0.16,
                },
            )
            self._click(self.REFEREES_MENU_OPTION)
        self.wait.until(EC.presence_of_element_located(self.REFEREES_PAGE))

    def is_referees_page_displayed(self):
        return any(
            element.is_displayed()
            for element in self.driver.find_elements(*self.REFEREES_PAGE)
        )

    def go_back(self):
        self._click(self.BACK_BUTTON)

    def select_filters(self, sport, location, gender):
        for filter_locator, option in (
            (self.SPORT_FILTER, sport),
            (self.LOCATION_FILTER, location),
            (self.GENDER_FILTER, gender),
        ):
            self._click(filter_locator)
            self._click((AppiumBy.ACCESSIBILITY_ID, option))

    def open_sport_filter(self):
        filter_chip = self.wait.until(
            EC.presence_of_element_located(self.SPORT_FILTER_CHIP)
        )
        current_filter = (filter_chip.get_attribute("content-desc") or "").strip()
        if not current_filter:
            raise AssertionError(Texts.SPORT_FILTER_LABEL_MISSING)

        current_filter_locator = (
            self.SPORT_FILTER
            if current_filter == Texts.SPORT_FILTER
            else (AppiumBy.ACCESSIBILITY_ID, current_filter)
        )
        if not self.driver.find_elements(*self.SPORT_LIST_SCRIM):
            self._click_when_ready(current_filter_locator)
            self.wait.until(EC.presence_of_element_located(self.SPORT_LIST_SCRIM))
            self.wait.until(EC.presence_of_element_located(self.ARCHERY_OPTION))

    def available_sports(self):
        self.open_sport_filter()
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

    def select_sports_in_order(self, sport_names):
        selected_sports = {Texts.ARCHERY}
        if self.driver.find_elements(*self.SPORT_LIST_SCRIM):
            self.wait.until(EC.presence_of_element_located(self.SPORT_LIST))
        else:
            filter_chip = self.wait.until(
                EC.presence_of_element_located(self.SPORT_FILTER_CHIP)
            )
            current_filter = (
                filter_chip.get_attribute("content-desc") or ""
            ).strip()
            if current_filter and current_filter != Texts.SPORT_FILTER:
                selected_sports.add(current_filter)
            self.open_sport_filter()

        for sport_name in sport_names:
            if sport_name in selected_sports:
                continue

            next_sport = self._scroll_to_sport(sport_name)
            self.wait.until(EC.element_to_be_clickable(next_sport)).click()
            selected_sports.add(sport_name)

            if any(name not in selected_sports for name in sport_names):
                self.wait.until(
                    EC.invisibility_of_element_located(self.SPORT_LIST_SCRIM)
                )
                self._click_when_ready(
                    (AppiumBy.ACCESSIBILITY_ID, sport_name)
                )
                self.wait.until(EC.presence_of_element_located(self.SPORT_LIST_SCRIM))
                self.wait.until(EC.presence_of_element_located(self.SPORT_LIST))
        return selected_sports

    def available_locations(self):
        self._click(self.LOCATION_FILTER)
        self.wait.until(EC.presence_of_element_located(self.LOCATION_LIST_SCRIM))
        self.wait.until(EC.presence_of_element_located(self.LOCATION_LIST))

        location_names = []
        while True:
            visible_names = self._visible_location_names()
            for location_name in visible_names:
                if location_name not in location_names:
                    location_names.append(location_name)

            can_scroll_more, next_visible_names = self._scroll_location_list("down")
            for location_name in next_visible_names:
                if location_name not in location_names:
                    location_names.append(location_name)
            if not can_scroll_more or next_visible_names == visible_names:
                break

        self._scroll_location_list_to_top()
        if not location_names:
            raise AssertionError(Texts.NO_LOCATIONS_FOUND)
        return location_names

    def select_locations_in_order(self, location_names):
        selected_locations = set()
        for location_name in location_names:
            next_location = self._scroll_to_location(location_name)
            self.wait.until(EC.element_to_be_clickable(next_location)).click()
            selected_locations.add(location_name)

            if any(name not in selected_locations for name in location_names):
                self.wait.until(
                    EC.invisibility_of_element_located(self.LOCATION_LIST_SCRIM)
                )
                location_filter_locator = self._current_location_filter_locator()
                self._click_when_ready(location_filter_locator)
                self.wait.until(
                    EC.presence_of_element_located(self.LOCATION_LIST_SCRIM)
                )
                self.wait.until(EC.presence_of_element_located(self.LOCATION_LIST))
        return selected_locations

    def clear_all_filters_if_present(self):
        if self.driver.find_elements(*self.CLEAR_ALL_BUTTON):
            self._click(self.CLEAR_ALL_BUTTON)

    def clear_all_filters(self):
        self._click(self.CLEAR_ALL_BUTTON)

    def scroll_filter_results(self, direction, count):
        for _ in range(count):
            scroll_view = self.wait.until(
                EC.presence_of_element_located(self.PAGE_SCROLL_VIEW)
            )
            self.driver.execute_script(
                "mobile: scrollGesture",
                {
                    "elementId": scroll_view.id,
                    "direction": direction,
                    "percent": 0.7,
                },
            )

    def select_gender_option(self, gender):
        option = (
            self.MALE_OPTION
            if gender == Texts.MALE
            else self.FEMALE_OPTION
        )
        self._click(option)

    def open_first_visible_referee(self):
        referee_card = self.wait.until(
            self._first_visible_referee_card,
            Texts.NO_REFEREE_CARD,
        )
        description = referee_card.get_attribute("content-desc") or ""
        self.wait.until(EC.element_to_be_clickable(referee_card)).click()
        return description

    def scroll_referee_details(self):
        for direction in ("down", "up"):
            scroll_view = self.wait.until(
                EC.presence_of_element_located(self.PAGE_SCROLL_VIEW)
            )
            self.driver.execute_script(
                "mobile: scrollGesture",
                {
                    "elementId": scroll_view.id,
                    "direction": direction,
                    "percent": 0.7,
                },
            )

    def open_reviews_tab(self):
        self._click(self.REVIEWS_TAB)

    def open_gallery_tab(self):
        self._click(self.GALLERY_TAB)

    def open_about_tab(self):
        self._click(self.ABOUT_TAB)

    def write_review_if_available(self):
        write_review_buttons = self.driver.find_elements(
            *self.WRITE_REVIEW_BUTTON
        )
        if not any(button.is_displayed() for button in write_review_buttons):
            return False

        self._click(self.WRITE_REVIEW_BUTTON)
        heading_field = self._clickable(self.REVIEW_HEADING_FIELD)
        heading_field.click()
        heading_field.send_keys(Texts.REVIEW_HEADING)
        description_field = self._clickable(self.REVIEW_DESCRIPTION_FIELD)
        description_field.click()
        description_field.send_keys(Texts.REVIEW_DESCRIPTION)
        self._click(self.REVIEW_RATING)
        self._click(self.SUBMIT_REVIEW_BUTTON)
        self.wait.until(
            EC.presence_of_element_located(self.REVIEW_CONFIRMATION_BUTTON)
        )
        self._click(self.REVIEW_CONFIRMATION_BUTTON)
        return True

    def clear_filters(self):
        self._click(self.CLEAR_FILTERS_BUTTON)
        self.wait.until(EC.invisibility_of_element_located(self.CLEAR_FILTERS_BUTTON))

    def search_official(self, identifier):
        search_field = self._clickable(self.SEARCH_FIELD)
        search_field.click()
        search_field.clear()
        search_field.send_keys(identifier)
        self.driver.press_keycode(66)
        return self._clickable(self._official_locator(identifier))

    def open_official(self, identifier):
        official = self.search_official(identifier)
        description = official.get_attribute("contentDescription") or ""
        official.click()
        self._clickable(self.ADD_FEE_BUTTON)
        return description

    def open_add_fee_form(self):
        self._click(self.ADD_FEE_BUTTON)
        self._clickable(self.FEE_FIELD)
        self._clickable(self.CANCEL_BUTTON)

    def cancel_add_fee(self):
        self._click(self.CANCEL_BUTTON)
        self._clickable(self.ADD_FEE_BUTTON)

    def enter_fee(self, fee):
        fee_field = self._clickable(self.FEE_FIELD)
        fee_field.click()
        fee_field.clear()
        fee_field.send_keys(fee)
        return fee_field.get_attribute("text")

    def save_fee(self):
        self._click(self.SAVE_BUTTON)
        self.wait.until(EC.invisibility_of_element_located(self.SAVE_BUTTON))

    def scroll_to_bottom(self):
        for _ in range(20):
            if not self._scroll("down"):
                return
        raise TimeoutException(Texts.DETAILS_NOT_AT_BOTTOM)

    def open_tab(self, tab_name, direction="down"):
        locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().descriptionContains("{tab_name}")',
        )
        tab = self._scroll_until_clickable(locator, direction)
        tab.click()

    def open_edit_fee_form(self):
        self._scroll_until_clickable(self.EDIT_FEE_BUTTON, "up").click()
        self._clickable(self.FEE_FIELD)
        self._clickable(self.SAVE_BUTTON)

    def is_fee_form_displayed(self):
        return bool(
            self._is_visible(self.FEE_FIELD)
            and self._is_visible(self.SAVE_BUTTON)
        )

    def is_add_fee_available(self):
        return self._is_visible(self.ADD_FEE_BUTTON)

    def is_edit_fee_available(self):
        return self._is_visible(self.EDIT_FEE_BUTTON)

    def _click(self, locator):
        self._clickable(locator).click()

    def _click_when_ready(self, locator):
        def click_fresh_element(current_driver):
            try:
                element = EC.element_to_be_clickable(locator)(current_driver)
                if element:
                    element.click()
                    return True
            except StaleElementReferenceException:
                return False
            return False

        self.wait.until(click_fresh_element)

    def _clickable(self, locator):
        return self.wait.until(EC.element_to_be_clickable(locator))

    def _visible_sport_names(self):
        return [
            name
            for option in self.driver.find_elements(*self.SPORT_OPTIONS)
            if (name := (option.get_attribute("content-desc") or "").strip())
        ]

    def _scroll_sport_list(self, direction):
        scroll_view = self.driver.find_element(*self.SPORT_LIST)
        can_scroll_more = self.driver.execute_script(
            "mobile: scrollGesture",
            {
                "elementId": scroll_view.id,
                "direction": direction,
                "percent": 0.8,
            },
        )
        return bool(can_scroll_more), self._visible_sport_names()

    def _scroll_sport_list_to_top(self):
        while True:
            visible_names = self._visible_sport_names()
            can_scroll_more, previous_names = self._scroll_sport_list("up")
            if not can_scroll_more or previous_names == visible_names:
                return

    def _scroll_to_sport(self, sport_name):
        escaped_name = sport_name.replace("\\", "\\\\").replace('"', '\\"')
        locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            "new UiScrollable(new UiSelector().scrollable(true))"
            f'.scrollIntoView(new UiSelector().description("{escaped_name}"))',
        )
        return self.driver.find_element(*locator)

    def _visible_location_names(self):
        return [
            name
            for option in self.driver.find_elements(*self.LOCATION_OPTIONS)
            if (name := (option.get_attribute("content-desc") or "").strip())
        ]

    def _scroll_location_list(self, direction):
        scroll_view = self.driver.find_element(*self.LOCATION_LIST)
        can_scroll_more = self.driver.execute_script(
            "mobile: scrollGesture",
            {
                "elementId": scroll_view.id,
                "direction": direction,
                "percent": 0.8,
            },
        )
        return bool(can_scroll_more), self._visible_location_names()

    def _scroll_location_list_to_top(self):
        while True:
            visible_names = self._visible_location_names()
            can_scroll_more, previous_names = self._scroll_location_list("up")
            if not can_scroll_more or previous_names == visible_names:
                return

    def _scroll_to_location(self, location_name):
        escaped_name = (
            location_name.replace("\\", "\\\\")
            .replace("\n", "\\n")
            .replace("\r", "\\r")
            .replace('"', '\\"')
        )
        locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            "new UiScrollable(new UiSelector().scrollable(true))"
            f'.scrollIntoView(new UiSelector().description("{escaped_name}"))',
        )
        return self.driver.find_element(*locator)

    def _current_location_filter_locator(self):
        if any(
            element.is_displayed() and element.get_attribute("clickable") == "true"
            for element in self.driver.find_elements(*self.LOCATION_FILTER)
        ):
            return self.LOCATION_FILTER

        root = ET.fromstring(self.driver.page_source)
        parents = {child: parent for parent in root.iter() for child in parent}
        gender = next(
            (
                node
                for node in root.iter()
                if node.get("content-desc") == Texts.GENDER_FILTER
            ),
            None,
        )
        if gender is None or gender not in parents:
            raise AssertionError(Texts.LOCATION_FILTER_NOT_IDENTIFIED)

        siblings = list(parents[gender])
        for sibling in reversed(siblings[: siblings.index(gender)]):
            if sibling.get("clickable") == "true":
                label = (sibling.get("content-desc") or "").strip()
                if label:
                    return (AppiumBy.ACCESSIBILITY_ID, label)

        raise AssertionError(Texts.LOCATION_FILTER_NOT_IDENTIFIED)

    def _first_visible_referee_card(self, driver):
        for referee_card in driver.find_elements(*self.REFEREE_CARDS):
            try:
                description = referee_card.get_attribute("content-desc") or ""
                if (
                    description.count("\n") >= 5
                    and referee_card.is_displayed()
                    and referee_card.is_enabled()
                ):
                    return referee_card
            except StaleElementReferenceException:
                continue
        return False

    def _is_visible(self, locator):
        return any(
            element.is_displayed()
            for element in self.driver.find_elements(*locator)
        )

    def _scroll(self, direction):
        scroll_view = self.driver.find_element(*self.SCROLL_VIEW)
        return self.driver.execute_script(
            "mobile: scrollGesture",
            {
                "elementId": scroll_view.id,
                "direction": direction,
                "percent": 0.7,
            },
        )

    def _scroll_until_clickable(self, locator, direction, max_scrolls=8):
        if direction not in ("up", "down"):
            raise ValueError(Texts.INVALID_SCROLL_DIRECTION)

        for scroll_count in range(max_scrolls + 1):
            try:
                return WebDriverWait(self.driver, 2).until(
                    EC.element_to_be_clickable(locator)
                )
            except TimeoutException:
                if scroll_count == max_scrolls or not self._scroll(direction):
                    raise

    @staticmethod
    def _official_locator(identifier):
        return (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().descriptionContains("{identifier}")',
        )
