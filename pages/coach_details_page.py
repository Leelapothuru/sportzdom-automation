"""Navigation, search, and filtering helpers for the Coaches directory.

The Home entry locator comes from the supplied Appium hierarchy. Coach list
items are located from their runtime accessibility text because no stable
coach item resource ID has been observed yet.
"""

import random
import re
from xml.etree import ElementTree

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class CoachDetailsPage:
    HOME_BUTTON = (AppiumBy.ACCESSIBILITY_ID, "Home\nHome")
    MENU_BUTTON = (AppiumBy.ACCESSIBILITY_ID, "Menu\nMenu")
    # Exact menu tile. A broader "contains Coaches" selector also matches the
    # Coaches shortcut embedded inside Home feed match cards.
    COACHES_MENU_ITEM = (
        AppiumBy.ACCESSIBILITY_ID,
        "Coaches\nFind guidance for your game",
    )
    SEARCH_FIELD = (AppiumBy.CLASS_NAME, "android.widget.EditText")
    FILTER_BUTTONS = {
        "sport": (AppiumBy.ACCESSIBILITY_ID, "Sport"),
        "location": (AppiumBy.ACCESSIBILITY_ID, "Location"),
        "gender": (AppiumBy.ACCESSIBILITY_ID, "Gender"),
    }
    TAB_CONTENT_SCROLLABLE = (
        AppiumBy.XPATH,
        "//*[@scrollable='true' and @class='android.view.View']",
    )
    MANAGE_TRAINING_BUTTON = (AppiumBy.ACCESSIBILITY_ID, "Manage training")
    TRAINING_FORM_HEADING = "New training series"
    DEFAULT_TIMEOUT = 20
    DIRECTORY_HEADING = "Find the right official for your game"
    DETAILS_HEADING = "Coach details"

    def __init__(self, driver, timeout=DEFAULT_TIMEOUT):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def open_coach_directory(self):
        """Open the directory from the menu without matching Home feed cards."""
        if self._is_coach_directory(self.driver.page_source):
            return

        if self.DETAILS_HEADING.casefold() in self.driver.page_source.casefold():
            self.driver.back()
            self.wait.until(lambda driver: self._is_coach_directory(driver.page_source))
            return

        coaches_items = self.driver.find_elements(*self.COACHES_MENU_ITEM)
        visible_coaches_items = [item for item in coaches_items if item.is_displayed()]
        if not visible_coaches_items:
            menu_buttons = self.driver.find_elements(*self.MENU_BUTTON)
            if not menu_buttons:
                raise AssertionError(
                    "Cannot open Coaches: the current screen has neither the "
                    "Coaches menu tile nor the bottom Menu button"
                )
            menu_button = menu_buttons[0]
            if menu_button.get_attribute("selected") != "true":
                before_menu = self.driver.page_source
                menu_button.click()
                self.wait.until(
                    lambda driver: driver.page_source != before_menu
                    and any(
                        item.is_displayed()
                        for item in driver.find_elements(*self.COACHES_MENU_ITEM)
                    )
                )
            visible_coaches_items = self.wait.until(
                lambda driver: [
                    item
                    for item in driver.find_elements(*self.COACHES_MENU_ITEM)
                    if item.is_displayed()
                ]
                or False
            )

        before_directory = self.driver.page_source
        visible_coaches_items[0].click()
        self.wait.until(
            lambda driver: self._is_coach_directory(driver.page_source)
            and driver.page_source != before_directory
        )

    def open_coach_directory_from_home(self):
        """Start on Home, then navigate through Menu to the Coaches directory."""
        app_package = self.driver.capabilities.get("appium:appPackage") or self.driver.capabilities.get(
            "appPackage"
        )
        if app_package:
            self.driver.activate_app(app_package)
        for _ in range(5):
            home_buttons = self.driver.find_elements(*self.HOME_BUTTON)
            if home_buttons and home_buttons[0].is_displayed():
                break
            before_back = self.driver.page_source
            self.driver.back()
            self.wait.until(lambda driver: driver.page_source != before_back)
        else:
            raise AssertionError(
                "Could not return to the Home feed from the current app screen"
            )

        home_button = self.wait.until(EC.element_to_be_clickable(self.HOME_BUTTON))
        if (home_button.get_attribute("selected") or "").casefold() != "true":
            before_home = self.driver.page_source
            home_button.click()
            self.wait.until(
                lambda driver: driver.page_source != before_home
                and (driver.find_element(*self.HOME_BUTTON).get_attribute("selected") or "")
                .casefold()
                == "true"
            )

        menu_button = self.wait.until(EC.element_to_be_clickable(self.MENU_BUTTON))
        if (menu_button.get_attribute("selected") or "").casefold() != "true":
            before_menu = self.driver.page_source
            menu_button.click()
            self.wait.until(
                lambda driver: driver.page_source != before_menu
                and any(
                    item.is_displayed()
                    for item in driver.find_elements(*self.COACHES_MENU_ITEM)
                )
            )

        coaches_item = self.wait.until(
            EC.element_to_be_clickable(self.COACHES_MENU_ITEM)
        )
        before_directory = self.driver.page_source
        coaches_item.click()
        self.wait.until(
            lambda driver: self._is_coach_directory(driver.page_source)
            and driver.page_source != before_directory
        )
        entries = self.wait.until(
            lambda driver: self._all_coach_entries(driver.page_source) or False
        )
        return entries

    def open_coach_details(self, coach_name=None):
        """Select a coach and await navigation to the profile screen.

        If coach_name is omitted, randomly select one of the first three
        visible coach cards. An exact name may be supplied when a test needs
        a specific coach.
        """
        accessible_label = None
        if coach_name is not None:
            coach_name = coach_name.strip()
            if not coach_name:
                raise ValueError("coach_name must not be empty")
        else:
            entries = self.wait.until(
                lambda driver: self._top_coach_entries(driver.page_source) or False
            )
            accessible_label, coach_name = random.choice(entries)

        before = self.driver.page_source
        locator = (
            self._coach_entry_locator(accessible_label)
            if accessible_label
            else self._coach_item_locator(coach_name.strip())
        )
        coach_item = self.wait.until(EC.element_to_be_clickable(locator))
        coach_item.click()
        try:
            details_source = self.wait.until(
                lambda driver: self._coach_details_source(
                    driver.page_source, coach_name
                )
                if driver.page_source != before
                else False
            )
        except TimeoutException as error:
            raise TimeoutException(
                f"Selecting {coach_name!r} did not leave the Coaches directory "
                "and open its details screen"
            ) from error
        self.selected_coach_name = coach_name
        return details_source

    def search_coaches(self, query):
        """Submit a coach search and return the updated result cards.

        For nonblank queries, wait until the result set changes from the
        populated directory. A blank query returns the unchanged result list.
        """
        initial_entries = self.wait.until(
            lambda driver: self._all_coach_entries(driver.page_source) or False
        )
        before = self.driver.page_source
        search_field = self.wait.until(EC.element_to_be_clickable(self.SEARCH_FIELD))
        search_field.click()
        search_field.clear()
        normalized_query = query.strip() if query else ""
        if normalized_query:
            search_field.send_keys(query)
        self.driver.press_keycode(66)

        if not normalized_query:
            # The app treats whitespace-only input as an empty search and keeps
            # the current directory results; do not wait for a change that will
            # not occur.
            return self.wait.until(
                lambda driver: self._all_coach_entries(driver.page_source) or False
            )

        self.wait.until(lambda driver: driver.page_source != before)

        def changed_result_set(driver):
            entries = self._all_coach_entries(driver.page_source)
            return (entries,) if entries != initial_entries else False

        return self.wait.until(changed_result_set)[0]

    def clear_coach_search(self):
        """Clear the search field and wait for the directory results to return."""
        search_field = self.wait.until(EC.element_to_be_clickable(self.SEARCH_FIELD))
        search_field.click()
        search_field.clear()
        self.driver.press_keycode(66)

        def restored_result_set(driver):
            entries = self._all_coach_entries(driver.page_source)
            return entries or False

        return self.wait.until(restored_result_set)

    def open_top_coach(self, position):
        """Open a one-based coach result position from the top of the directory."""
        if position < 1:
            raise ValueError("position must be 1 or greater")

        entries = self.wait.until(
            lambda driver: self._top_coach_entries(driver.page_source) or False
        )
        if position > len(entries):
            raise AssertionError(
                f"Requested top result {position}, but only {len(entries)} coach "
                "result(s) are visible"
            )

        accessible_label, coach_name = entries[position - 1]
        before = self.driver.page_source
        coach_item = self.wait.until(
            EC.element_to_be_clickable(self._coach_entry_locator(accessible_label))
        )
        coach_item.click()
        try:
            details_source = self.wait.until(
                lambda driver: self._coach_details_source(
                    driver.page_source, coach_name
                )
                if driver.page_source != before
                else False
            )
        except TimeoutException as error:
            raise TimeoutException(
                f"Selecting top coach result {position} ({coach_name!r}) did not "
                "open its details screen"
            ) from error
        self.selected_coach_name = coach_name
        return details_source

    def open_details_tab(self, tab_name):
        """Select a currently available Coach Details tab and await selection."""
        tab_locator = self._details_tab_locator(tab_name)
        if tab_locator is None:
            allowed = ", ".join(self.available_details_tabs()) or "none"
            raise ValueError(
                f"Coach Details tab {tab_name!r} is unavailable; visible tabs: {allowed}"
            )

        tab = self.wait.until(EC.element_to_be_clickable(tab_locator))
        tab.click()
        self.wait.until(
            lambda driver: (
                driver.find_element(*tab_locator).get_attribute("selected") or ""
            ).casefold()
            == "true"
        )
        return self.driver.page_source

    def available_details_tabs(self):
        """Return tab names discovered from currently displayed accessibility labels."""
        try:
            root = ElementTree.fromstring(self.driver.page_source)
        except ElementTree.ParseError as error:
            raise AssertionError("Appium returned an invalid widget hierarchy") from error

        tabs = []
        for node in root.iter():
            if node.attrib.get("displayed", "true").lower() != "true":
                continue
            if node.attrib.get("clickable", "false").lower() != "true":
                continue
            label = node.attrib.get("content-desc") or node.attrib.get("text", "")
            if "\nTab " not in label or " of " not in label:
                continue
            name = label.split("\nTab ", 1)[0].strip()
            if name and name not in tabs:
                tabs.append(name)
        return tabs

    def student_record_counts(self):
        """Read Enrolled/Requests counts, returning None when the tab is absent."""
        source = self.driver.page_source
        enrolled = re.search(r"Enrolled\s*\((\d+)\)", source, re.IGNORECASE)
        requests = re.search(r"Requests\s*\((\d+)\)", source, re.IGNORECASE)
        if enrolled is None and requests is None:
            return None
        return {
            "enrolled": int(enrolled.group(1)) if enrolled else 0,
            "requests": int(requests.group(1)) if requests else 0,
        }

    def review_count(self):
        """Return the displayed review count, or None if the page exposes no count."""
        source = self.driver.page_source
        match = re.search(r"\b(\d+)\s+reviews?\b", source, re.IGNORECASE)
        if match:
            return int(match.group(1))
        if "no reviews yet" in source.casefold():
            return 0
        return None

    def visible_clickable_labels(self):
        """Return text/accessibility labels for currently displayed actions."""
        try:
            root = ElementTree.fromstring(self.driver.page_source)
        except ElementTree.ParseError as error:
            raise AssertionError("Appium returned an invalid widget hierarchy") from error

        labels = []
        for node in root.iter():
            if node.attrib.get("displayed", "true").lower() != "true":
                continue
            if node.attrib.get("clickable", "false").lower() != "true":
                continue
            label = (node.attrib.get("content-desc") or node.attrib.get("text", "")).strip()
            if label and label not in labels:
                labels.append(label)
        return labels

    def has_visible_action(self, keyword):
        """Check for a currently displayed clickable label containing a keyword."""
        normalized_keyword = keyword.strip().casefold()
        return any(
            normalized_keyword in label.casefold()
            for label in self.visible_clickable_labels()
        )

    def perform_student_request_action(self, action):
        """Accept or reject one visible pending request and verify its count drops."""
        normalized_action = action.strip().casefold()
        action_keywords = {
            "accept": ("accept",),
            "reject": ("reject", "decline"),
        }
        if normalized_action not in action_keywords:
            raise ValueError("action must be 'accept' or 'reject'")

        counts = self.student_record_counts()
        if counts is None or counts["requests"] < 1:
            raise AssertionError("No pending student request is available for an action")

        action_button = self._visible_action_element(action_keywords[normalized_action])
        if action_button is None:
            raise AssertionError(
                f"A pending request exists, but no {normalized_action} action is visible"
            )
        action_button.click()

        def request_count_decreased(driver):
            current_count = self._student_request_count(driver.page_source)
            return (
                current_count
                if current_count is not None and current_count < counts["requests"]
                else False
            )

        return self.wait.until(request_count_decreased)

    def open_review_reply_editor(self):
        """Open the visible Reply action and return its displayed text editor."""
        reply_button = self._visible_action_element(("reply",))
        if reply_button is None:
            raise AssertionError("Reviews are available, but no Reply action is visible")
        reply_button.click()
        return self.wait.until(self._visible_text_editor)

    def submit_review_reply(self, reply_text):
        """Submit a nonblank review reply and wait until the reply is displayed."""
        if not reply_text or not reply_text.strip():
            raise ValueError("reply_text must not be empty")

        editor = self.wait.until(self._visible_text_editor)
        editor.click()
        editor.clear()
        editor.send_keys(reply_text.strip())
        submit_button = self._visible_action_element(("send", "submit", "post"))
        if submit_button is None:
            submit_button = self._visible_action_element(("reply",))
        if submit_button is None:
            raise AssertionError("Reply editor has no visible Send/Submit action")
        before_submit = self.driver.page_source
        submit_button.click()

        def reply_was_submitted(driver):
            source = driver.page_source
            if reply_text.strip().casefold() not in source.casefold():
                return False
            if source == before_submit:
                return False
            editor_after_submit = self._visible_text_editor(driver)
            if editor_after_submit:
                entered_text = (editor_after_submit.get_attribute("text") or "").strip()
                if entered_text.casefold() == reply_text.strip().casefold():
                    return False
            return source

        return self.wait.until(reply_was_submitted)

    def _details_tab_locator(self, tab_name):
        try:
            root = ElementTree.fromstring(self.driver.page_source)
        except ElementTree.ParseError as error:
            raise AssertionError("Appium returned an invalid widget hierarchy") from error

        for node in root.iter():
            if node.attrib.get("displayed", "true").lower() != "true":
                continue
            if node.attrib.get("clickable", "false").lower() != "true":
                continue
            label = node.attrib.get("content-desc") or node.attrib.get("text", "")
            if "\nTab " not in label or " of " not in label:
                continue
            if label.split("\nTab ", 1)[0].strip().casefold() == tab_name.casefold():
                if node.attrib.get("content-desc"):
                    return (AppiumBy.ACCESSIBILITY_ID, node.attrib["content-desc"])
                literal = self._xpath_literal(node.attrib.get("text", ""))
                return (AppiumBy.XPATH, f"//*[@clickable='true' and @text={literal}]")
        return None

    @staticmethod
    def _student_request_count(source):
        match = re.search(r"Requests\s*\((\d+)\)", source, re.IGNORECASE)
        return int(match.group(1)) if match else None

    def _visible_action_element(self, keywords):
        try:
            root = ElementTree.fromstring(self.driver.page_source)
        except ElementTree.ParseError as error:
            raise AssertionError("Appium returned an invalid widget hierarchy") from error

        for node in root.iter():
            if node.attrib.get("displayed", "true").lower() != "true":
                continue
            if node.attrib.get("clickable", "false").lower() != "true":
                continue
            label = node.attrib.get("content-desc") or node.attrib.get("text", "")
            if not any(keyword in label.casefold() for keyword in keywords):
                continue
            if node.attrib.get("content-desc"):
                locator = (AppiumBy.ACCESSIBILITY_ID, node.attrib["content-desc"])
            else:
                literal = self._xpath_literal(node.attrib.get("text", ""))
                locator = (AppiumBy.XPATH, f"//*[@clickable='true' and @text={literal}]")
            for element in self.driver.find_elements(*locator):
                if element.is_displayed() and element.is_enabled():
                    return element
        return None

    def _visible_text_editor(self, driver):
        editors = driver.find_elements(*self.SEARCH_FIELD)
        return next(
            (editor for editor in editors if editor.is_displayed() and editor.is_enabled()),
            False,
        )

    def scroll_details_tab_to_edge(self, direction, max_gestures=20):
        """Scroll tab content to its top or bottom using its live vertical bounds.

        The scrollable element is reacquired before every gesture because the
        app replaces this view when content or tab state changes.
        """
        if direction not in ("up", "down"):
            raise ValueError("direction must be 'up' or 'down'")
        if max_gestures < 1:
            raise ValueError("max_gestures must be at least 1")

        for gesture_count in range(1, max_gestures + 1):
            scrollables = self.driver.find_elements(*self.TAB_CONTENT_SCROLLABLE)
            if not scrollables:
                # This tab has no separately scrollable content; it fits in view.
                return 0
            try:
                can_scroll_more = self.driver.execute_script(
                    "mobile: scrollGesture",
                    {
                        "elementId": scrollables[0].id,
                        "direction": direction,
                        "percent": 0.7,
                    },
                )
            except StaleElementReferenceException:
                # Reacquire on the next iteration if Flutter replaced the node.
                continue
            if not can_scroll_more:
                return gesture_count

        raise TimeoutException(
            f"Coach Details tab content did not reach the {direction} edge after "
            f"{max_gestures} scroll gestures"
        )

    def open_manage_training(self):
        """Open Manage Training and wait for the training series form."""
        before = self.driver.page_source
        self.wait.until(
            EC.element_to_be_clickable(self.MANAGE_TRAINING_BUTTON)
        ).click()
        return self.wait.until(
            lambda driver: driver.page_source
            if self.TRAINING_FORM_HEADING.casefold() in driver.page_source.casefold()
            and driver.page_source != before
            else False
        )

    def apply_filter(self, filter_name, option):
        """Choose a visible option from Sport, Location, or Gender filters.

        Filter button IDs and the clickable option node attributes are taken
        from the live Coaches hierarchy. The option is matched exactly against
        either its accessibility description or visible text.
        """
        normalized_filter = filter_name.strip().casefold()
        if normalized_filter not in self.FILTER_BUTTONS:
            allowed = ", ".join(name.title() for name in self.FILTER_BUTTONS)
            raise ValueError(f"Unsupported coach filter {filter_name!r}; use {allowed}")
        if not option or not option.strip():
            raise ValueError("filter option must not be empty")
        option = option.strip()
        if not self.is_coach_directory_visible():
            raise AssertionError("Coach filters can only be applied from the directory")

        previous_count = self.active_filter_count()
        filter_button = self.wait.until(
            EC.element_to_be_clickable(self.FILTER_BUTTONS[normalized_filter])
        )
        filter_button.click()
        option_literal = self._xpath_literal(option)
        option_locator = (
            AppiumBy.XPATH,
            "//*[@clickable='true' and "
            f"(@content-desc={option_literal} or @text={option_literal})]",
        )
        self._select_filter_option(option_locator, option)

        def filter_was_applied(driver):
            source = driver.page_source
            return source if self._active_filter_count(source) > previous_count else False

        source = self.wait.until(filter_was_applied)
        if option.casefold() not in source.casefold():
            raise AssertionError(
                f"The {filter_name} filter did not show selected option {option!r}"
            )
        return self._all_coach_entries(source)

    def _select_filter_option(self, locator, option):
        """Find and select an option, scrolling the filter list when needed."""
        scroll_area = self._filter_scroll_area()
        for _ in range(20):
            for element in self.driver.find_elements(*locator):
                if element.is_displayed() and element.is_enabled():
                    element.click()
                    return
            if scroll_area is None:
                break
            can_scroll = self.driver.execute_script(
                "mobile: scrollGesture",
                {**scroll_area, "direction": "down", "percent": 0.7},
            )
            if not can_scroll:
                break

        raise TimeoutException(
            f"Coach filter option {option!r} was not found in the filter list"
        )

    def _filter_scroll_area(self):
        """Get the visible scrollable bounds from the current widget hierarchy."""
        try:
            root = ElementTree.fromstring(self.driver.page_source)
        except ElementTree.ParseError as error:
            raise AssertionError("Appium returned an invalid widget hierarchy") from error

        for node in root.iter():
            if node.attrib.get("scrollable", "false").lower() != "true":
                continue
            bounds = re.fullmatch(
                r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                node.attrib.get("bounds", ""),
            )
            if bounds is None:
                continue
            left, top, right, bottom = map(int, bounds.groups())
            return {
                "left": left + 8,
                "top": top + 8,
                "width": max(1, right - left - 16),
                "height": max(1, bottom - top - 16),
            }
        return None

    def clear_filters(self):
        """Clear all active Coach directory filters and wait for the reset."""
        if self.active_filter_count() == 0:
            return

        clear_literal = self._xpath_literal("Clear all")
        clear_locator = (
            AppiumBy.XPATH,
            "//*[@clickable='true' and "
            f"(@content-desc={clear_literal} or @text={clear_literal})]",
        )
        self.wait.until(EC.element_to_be_clickable(clear_locator)).click()
        self.wait.until(lambda driver: self._active_filter_count(driver.page_source) == 0)

    def active_filter_count(self):
        """Return the active filter count displayed in the directory heading."""
        return self._active_filter_count(self.driver.page_source)

    def coach_entries(self):
        """Return visible coach cards as (accessibility label, display name)."""
        return self._all_coach_entries(self.driver.page_source)

    @staticmethod
    def _active_filter_count(source):
        match = re.search(r"\b(\d+) active\b", source, flags=re.IGNORECASE)
        return int(match.group(1)) if match else 0

    @classmethod
    def _is_coach_directory(cls, source):
        return cls.DIRECTORY_HEADING.casefold() in source.casefold()

    def is_coach_directory_visible(self):
        """Return whether the Coaches results screen is currently displayed."""
        return self._is_coach_directory(self.driver.page_source)

    def return_to_coach_directory(self):
        """Return from Coach Details to the results list after a navigation test."""
        source = self.driver.page_source
        if self._is_coach_directory(source):
            return
        if self.DETAILS_HEADING.casefold() not in source.casefold():
            raise AssertionError(
                "Cannot return to Coaches: current screen is neither Coach Details "
                "nor the Coaches directory"
            )

        self.driver.back()
        self.wait.until(lambda driver: self._is_coach_directory(driver.page_source))

    @classmethod
    def _coach_details_source(cls, source, coach_name):
        """Return the page source only when it is past the directory screen."""
        if cls._is_coach_directory(source):
            return False
        if coach_name.casefold() not in source.casefold():
            return False
        return source

    @staticmethod
    def _top_coach_entries(source):
        """Return (accessible label, display name) for up to three top rows."""
        return CoachDetailsPage._all_coach_entries(source)[:3]

    @staticmethod
    def _all_coach_entries(source):
        """Return visible coach result cards ordered from top to bottom."""
        try:
            root = ElementTree.fromstring(source)
        except ElementTree.ParseError as error:
            raise AssertionError("Appium returned an invalid widget hierarchy") from error

        entries = []
        for order, node in enumerate(root.iter()):
            if node.attrib.get("clickable", "false").lower() != "true":
                continue
            if node.attrib.get("displayed", "true").lower() != "true":
                continue
            label = node.attrib.get("content-desc", "").strip()
            lines = [line.strip() for line in label.splitlines() if line.strip()]
            # Coach result cards expose avatar initial, name, sport, location,
            # status, and fee together in their accessibility description.
            if len(lines) < 5 or "find the right official" in label.casefold():
                continue
            try:
                bounds = node.attrib.get("bounds", "")
                top = int(bounds.split("][", 1)[0].rsplit(",", 1)[1].lstrip("["))
            except (IndexError, ValueError):
                top = order
            entries.append((top, order, label, lines[1]))

        entries.sort(key=lambda entry: (entry[0], entry[1]))
        return [(label, name) for _, _, label, name in entries]

    def _coach_entry_locator(self, accessible_label):
        """Locate one exact result card, including sport when names repeat."""
        return (
            AppiumBy.XPATH,
            "//*[@clickable='true' and @content-desc="
            f"{self._xpath_literal(accessible_label)}]",
        )

    def is_coach_name_visible(self, coach_name):
        """Return whether the current accessibility hierarchy contains a name."""
        return coach_name.casefold() in self.driver.page_source.casefold()

    def _coach_item_locator(self, coach_name):
        """Build an XPath for a clickable node labelled with the requested name.

        Validate that the current tree contains the configured coach before
        returning the XPath. This avoids clicking an unrelated coach card.
        """
        name = coach_name.casefold()
        try:
            self.wait.until(
                lambda driver: self._hierarchy_contains_name(
                    driver.page_source, name
                )
            )
        except TimeoutException as error:
            raise TimeoutException(
                f"Coach {coach_name!r} was not present in the directory after waiting "
                "for results to load"
            ) from error

        name_literal = self._xpath_literal(coach_name)
        labelled_node = (
            f"contains(@content-desc, {name_literal}) or "
            f"contains(@text, {name_literal})"
        )
        return (
            AppiumBy.XPATH,
            f"//*[@clickable='true' and ({labelled_node})]"
            f" | //*[@clickable='true'][.//*[{labelled_node}]]",
        )

    @staticmethod
    def _hierarchy_contains_name(source, expected_name):
        """Check whether an exact-name target is exposed in the current tree."""
        try:
            root = ElementTree.fromstring(source)
        except ElementTree.ParseError as error:
            raise AssertionError("Appium returned an invalid widget hierarchy") from error
        return any(
            expected_name in node.attrib.get("content-desc", "").casefold()
            or expected_name in node.attrib.get("text", "").casefold()
            for node in root.iter()
        )

    @staticmethod
    def _xpath_literal(value):
        """Quote a string safely for XPath 1.0."""
        if "'" not in value:
            return f"'{value}'"
        if '"' not in value:
            return f'"{value}"'
        parts = value.split("'")
        return "concat(" + ", \"'\", ".join(f"'{part}'" for part in parts) + ")"


class CoachTrainingFormPage:
    HEADING = "New training series"
    CREATE_BUTTON = (AppiumBy.ACCESSIBILITY_ID, "Create training series")
    SCROLL_VIEW = (AppiumBy.CLASS_NAME, "android.widget.ScrollView")
    EDIT_TEXT = (AppiumBy.CLASS_NAME, "android.widget.EditText")
    REQUIRED_SECTIONS = ("Basics", "Who it's for", "Schedule", "Location & fee")
    DEFAULT_TIMEOUT = 20

    def __init__(self, driver, timeout=DEFAULT_TIMEOUT):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def is_visible(self):
        return self.HEADING.casefold() in self.driver.page_source.casefold()

    def assert_loaded(self):
        self.wait.until(
            lambda driver: driver.page_source
            if self.HEADING.casefold() in driver.page_source.casefold()
            else False
        )
        missing = []
        for section in self.REQUIRED_SECTIONS:
            try:
                self.scroll_until_section_visible(section)
            except AssertionError:
                missing.append(section)
        if missing:
            raise AssertionError(f"Coach Training Form is missing sections: {missing}")
        if not self.driver.find_elements(*self.CREATE_BUTTON):
            raise AssertionError("Coach Training Form has no Create training series control")
        self.scroll_to_edge("up")
        return self.driver.page_source

    def scroll_to_edge(self, direction, max_gestures=20):
        """Scroll the form's verified ScrollView to its top or bottom edge."""
        if direction not in ("up", "down"):
            raise ValueError("direction must be 'up' or 'down'")

        for gesture_count in range(1, max_gestures + 1):
            scroll_views = self.driver.find_elements(*self.SCROLL_VIEW)
            if not scroll_views:
                raise AssertionError("Coach Training Form ScrollView was not found")
            try:
                can_scroll = self.driver.execute_script(
                    "mobile: scrollGesture",
                    {
                        "elementId": scroll_views[0].id,
                        "direction": direction,
                        "percent": 0.7,
                    },
                )
            except StaleElementReferenceException:
                continue
            if not can_scroll:
                return gesture_count

        raise TimeoutException(
            f"Coach Training Form did not reach the {direction} edge after "
            f"{max_gestures} gestures"
        )

    def scroll_until_section_visible(self, section_name, max_gestures=20):
        """Scroll down until the requested section is present in the live tree."""
        for _ in range(max_gestures + 1):
            if self.hierarchy_contains_text(self.driver.page_source, section_name):
                return
            scroll_views = self.driver.find_elements(*self.SCROLL_VIEW)
            if not scroll_views:
                raise AssertionError("Coach Training Form ScrollView was not found")
            can_scroll = self.driver.execute_script(
                "mobile: scrollGesture",
                {
                    "elementId": scroll_views[0].id,
                    "direction": "down",
                    "percent": 0.7,
                },
            )
            # The final gesture can reveal the requested section while Appium
            # simultaneously reports that the scroll edge has been reached.
            # Inspect the updated hierarchy before treating that as failure.
            if self.hierarchy_contains_text(self.driver.page_source, section_name):
                return
            if not can_scroll:
                break
        raise AssertionError(
            f"Coach Training Form section {section_name!r} did not become visible"
        )

    @staticmethod
    def hierarchy_contains_text(source, expected_text):
        """Search decoded widget text so XML entities such as '&amp;' match."""
        try:
            root = ElementTree.fromstring(source)
        except ElementTree.ParseError as error:
            raise AssertionError("Appium returned an invalid training form hierarchy") from error
        expected = expected_text.casefold()
        return any(
            expected
            in " ".join(
                (node.attrib.get("text", ""), node.attrib.get("content-desc", ""))
            ).casefold()
            for node in root.iter()
        )

    def select_option(self, option_name):
        """Select a rendered choice by its inspected accessibility label."""
        for _ in range(20):
            options = self.driver.find_elements(
                AppiumBy.ACCESSIBILITY_ID, option_name
            )
            visible_options = [option for option in options if option.is_displayed()]
            if visible_options:
                option = visible_options[0]
                if (option.get_attribute("selected") or "").casefold() != "true":
                    option.click()
                self.wait.until(
                    lambda driver: (
                        driver.find_element(
                            AppiumBy.ACCESSIBILITY_ID, option_name
                        ).get_attribute("selected")
                        or ""
                    ).casefold()
                    == "true"
                )
                return

            scroll_views = self.driver.find_elements(*self.SCROLL_VIEW)
            if not scroll_views or not self.driver.execute_script(
                "mobile: scrollGesture",
                {
                    "elementId": scroll_views[0].id,
                    "direction": "down",
                    "percent": 0.55,
                },
            ):
                break

        raise AssertionError(
            f"Coach Training Form option {option_name!r} was not found on screen"
        )

    def select_skill_level(self, preferred_level="Beginner"):
        """Select a skill level, avoiding Beginner when it is already selected."""
        levels = ("Beginner", "Intermediate", "Advanced")
        if preferred_level not in levels:
            raise ValueError(f"preferred_level must be one of {levels}")

        self.scroll_until_section_visible("Who it's for")
        available = {}
        for level in levels:
            options = self.driver.find_elements(AppiumBy.ACCESSIBILITY_ID, level)
            visible = [option for option in options if option.is_displayed()]
            if visible:
                available[level] = visible[0]

        if not available:
            raise AssertionError("No skill level options are visible on the training form")

        selected_level = next(
            (
                level
                for level, option in available.items()
                if (option.get_attribute("selected") or "").casefold() == "true"
            ),
            None,
        )
        preferred_order = (preferred_level,) + tuple(
            level for level in levels if level != preferred_level
        )
        target_level = next(
            (
                level
                for level in preferred_order
                if level in available and level != selected_level
            ),
            None,
        )

        if target_level is None:
            if selected_level is not None:
                return selected_level
            raise AssertionError(
                f"No selectable skill level found; visible options: {tuple(available)}"
            )

        self.select_option(target_level)
        return target_level

    def fill_section_inputs(self, section_name, values, start_index=0):
        """Fill the live EditText controls grouped under an inspected section."""
        if start_index < 0:
            raise ValueError("start_index must be zero or greater")
        self.scroll_until_section_visible(section_name)
        for offset, value in enumerate(values):
            index = start_index + offset
            editors = self._scroll_until_section_editor(
                section_name, index
            )
            if index >= len(editors):
                raise AssertionError(
                    f"Section {section_name!r} has {len(editors)} text field(s); "
                    f"cannot fill requested field {index + 1}"
                )
            editor = editors[index]
            editor.click()
            editor.clear()
            editor.send_keys(str(value))
            self._dismiss_keyboard()

        filled_values = [
            (editor.get_attribute("text") or "").strip()
            for editor in self._editors_in_section(section_name)
        ]
        for offset, value in enumerate(values):
            index = start_index + offset
            if index >= len(filled_values) or str(value).strip() != filled_values[index]:
                raise AssertionError(
                    f"Section {section_name!r} did not retain entered value {value!r}"
                )
        return filled_values

    def _scroll_until_section_editor(
        self, section_name, editor_index, max_gestures=20
    ):
        """Scroll until the requested section text field is in the live hierarchy."""
        for _ in range(max_gestures + 1):
            editors = self._editors_in_section(section_name)
            if editor_index < len(editors):
                return editors

            scroll_views = self.driver.find_elements(*self.SCROLL_VIEW)
            if not scroll_views:
                raise AssertionError("Coach Training Form ScrollView was not found")
            can_scroll = self.driver.execute_script(
                "mobile: scrollGesture",
                {
                    "elementId": scroll_views[0].id,
                    "direction": "down",
                    "percent": 0.55,
                },
            )
            # Check the updated hierarchy even when the last gesture reaches
            # the edge; the requested field may have appeared on that gesture.
            editors = self._editors_in_section(section_name)
            if editor_index < len(editors):
                return editors
            if not can_scroll:
                break

        return self._editors_in_section(section_name)

    def scroll_to_training_location_fields(self):
        """Scroll until the location card's City and State inputs are present."""
        self.scroll_until_section_visible("Location & fee")
        editors = self._scroll_until_section_editor("Location & fee", 3)
        if len(editors) < 4:
            raise AssertionError(
                "Training location City and State fields did not become visible"
            )

    def set_time(self, time_kind, hour, minute, period):
        """Set a start/end time using the observed native text-mode time picker."""
        normalized_kind = time_kind.strip().casefold()
        if normalized_kind not in ("starts", "ends"):
            raise ValueError("time_kind must be 'Starts' or 'Ends'")
        if not 1 <= int(hour) <= 12 or not 0 <= int(minute) <= 59:
            raise ValueError("hour must be 1..12 and minute must be 0..59")
        normalized_period = period.strip().upper()
        if normalized_period not in ("AM", "PM"):
            raise ValueError("period must be 'AM' or 'PM'")

        # The flow may have scrolled to the lower Location & fee fields first.
        # Return to the top, then scroll to Schedule before opening the picker.
        self.scroll_to_edge("up")
        self.scroll_until_section_visible("Schedule")
        time_labels = (
            ("Pick a start time", "Starts time, not set")
            if normalized_kind == "starts"
            else ("Pick an end time", "Ends time, not set")
        )

        def find_time_button(driver):
            for label in time_labels:
                buttons = driver.find_elements(AppiumBy.ACCESSIBILITY_ID, label)
                visible = next(
                    (button for button in buttons if button.is_displayed() and button.is_enabled()),
                    None,
                )
                if visible is not None:
                    return visible
            return False

        time_button = self.wait.until(find_time_button)
        time_button.click()
        self.wait.until(
            EC.element_to_be_clickable(
                (AppiumBy.ACCESSIBILITY_ID, "Switch to text input mode")
            )
        ).click()

        time_editors = self.wait.until(
            lambda driver: [
                editor
                for editor in driver.find_elements(*self.EDIT_TEXT)
                if editor.is_displayed() and editor.is_enabled()
            ]
            if len(
                [
                    editor
                    for editor in driver.find_elements(*self.EDIT_TEXT)
                    if editor.is_displayed() and editor.is_enabled()
                ]
            )
            == 2
            else False
        )
        for editor, value in zip(time_editors, (str(hour), f"{int(minute):02d}")):
            editor.click()
            editor.clear()
            editor.send_keys(value)
        # The native time picker stays open while the text keyboard is visible.
        # Calling hide_keyboard() here can dismiss the picker itself, making the
        # period and OK controls disappear before they can be selected.
        self.wait.until(
            EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, normalized_period))
        ).click()
        self.wait.until(
            EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "OK"))
        ).click()
        self.wait.until(
            lambda driver: self.HEADING.casefold() in driver.page_source.casefold()
            and not any(
                driver.find_elements(AppiumBy.ACCESSIBILITY_ID, label)
                for label in time_labels
            )
        )

    def submit_empty(self):
        """Submit an untouched form from its bottom to exercise required fields."""
        if not self.is_visible():
            self.assert_loaded()
        self.scroll_to_edge("down")
        before = self.driver.page_source
        self.wait.until(EC.element_to_be_clickable(self.CREATE_BUTTON)).click()
        source = self.wait.until(
            lambda driver: driver.page_source
            if "fields still need your attention" in driver.page_source.casefold()
            and driver.page_source != before
            else False
        )
        if self.HEADING.casefold() not in source.casefold():
            raise AssertionError("Empty submit unexpectedly left the Coach Training Form")
        return source

    def submit_valid(self):
        """Submit the completed positive-flow form and wait for a page transition."""
        self.scroll_to_edge("down")
        before = self.driver.page_source
        self.wait.until(EC.element_to_be_clickable(self.CREATE_BUTTON)).click()

        def submitted(driver):
            source = driver.page_source
            if source == before:
                return False
            if "fields still need your attention" in source.casefold():
                return source
            if self.HEADING.casefold() not in source.casefold():
                return source
            return False

        return self.wait.until(submitted)

    def _editors_in_section(self, section_name):
        try:
            root = ElementTree.fromstring(self.driver.page_source)
        except ElementTree.ParseError as error:
            raise AssertionError("Appium returned an invalid training form hierarchy") from error

        parents = {child: parent for parent in root.iter() for child in parent}
        edit_nodes = [
            node
            for node in root.iter()
            if node.attrib.get("class") == "android.widget.EditText"
        ]
        elements = self.driver.find_elements(*self.EDIT_TEXT)
        if len(edit_nodes) != len(elements):
            raise AssertionError(
                "Training form hierarchy and EditText elements disagree: "
                f"{len(edit_nodes)} widget node(s), {len(elements)} element(s)"
            )

        section_elements = []
        for node, element in zip(edit_nodes, elements):
            ancestor = parents.get(node)
            while ancestor is not None:
                label = ancestor.attrib.get("content-desc", "")
                if section_name.casefold() in label.casefold():
                    section_elements.append(element)
                    break
                ancestor = parents.get(ancestor)
        return section_elements

    def _dismiss_keyboard(self):
        try:
            if self.driver.is_keyboard_shown():
                self.driver.hide_keyboard()
        except (AttributeError, StaleElementReferenceException):
            return
