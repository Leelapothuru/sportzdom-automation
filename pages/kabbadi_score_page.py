import time
from typing import NamedTuple

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.support import expected_conditions as EC

from pages.football_play_page import FootballPlayPage
from utils.kabbadi_score_texts import KabbadiScoreTexts as Texts
from utils.waits import wait_until


class KabbadiMatchSetupResult(NamedTuple):
    own_team: str
    opponent_team: str
    duration: str
    venue: str
    submitted: bool


def _player_description(player):
    for attempt in range(2):
        try:
            description = player.get_attribute("contentDescription") or ""
            if description:
                return description
            return player.get_attribute("text") or ""
        except StaleElementReferenceException:
            return ""
        except WebDriverException as error:
            message = str(error).casefold()
            if "socket hang up" not in message or attempt == 1:
                raise RuntimeError(
                    "Appium/UIAutomator2 lost its connection while reading "
                    "a player element. Restart the Appium server and UIAutomator2 "
                    "session, then rerun the test."
                ) from error
            time.sleep(0.5)

def _player_key(description):
    return description.splitlines()[0].strip()

def _is_player_playing(description):
    return any(
        "playing" in line.casefold()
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
        f"{element_name} was not visible after scrolling {direction}."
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
        f"{page_name} page did not reach the {edge} while scrolling slowly."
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

def _xpath_literal(value):
    if "'" not in value:
        return "'%s'" % value
    if '"' not in value:
        return '"%s"' % value
    parts = value.split("'")
    return "concat(%s)" % ", \"'\", ".join(
        "'%s'" % part for part in parts
    )

def _select_raid_player_and_click_raid_by(driver, excluded_player_names=None):
    excluded_player_names = {
        name.casefold()
        for name in (excluded_player_names or [])
    }
    if not excluded_player_names:
        new_raid_locator = (
            AppiumBy.XPATH,
            '//android.widget.Button[@content-desc="New raid"]',
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(new_raid_locator),
            30,
        ).click()

    window_size = driver.get_window_size()
    scroll_view_locator = (
        AppiumBy.XPATH,
        "//android.widget.ScrollView[@scrollable='true']",
    )
    player_locator = (
        AppiumBy.XPATH,
        "//android.widget.ImageView[@clickable='true' "
        "and normalize-space(@content-desc)!='']",
    )

    deadline = time.monotonic() + 60
    selected_player = None
    while time.monotonic() < deadline:
        candidates = []
        for player in driver.find_elements(*player_locator):
            try:
                description = _player_description(player)
                lines = [
                    line.strip()
                    for line in description.splitlines()
                    if line.strip()
                ]
                bounds = player.rect
                if (
                    player.is_displayed()
                    and player.is_enabled()
                    and lines
                    and bounds["y"] >= int(window_size["height"] * 0.15)
                    and bounds["y"] + bounds["height"]
                    <= int(window_size["height"] * 0.92)
                ):
                    candidates.append((bounds["y"], bounds["x"], player, lines))
            except StaleElementReferenceException:
                continue

        if candidates:
            for _y, _x, player, lines in sorted(candidates):
                player_name = lines[0]
                if player_name.casefold() in excluded_player_names:
                    continue
                selected_player = player
                selected_lines = lines
                selected_player.click()
                break
            if selected_player is not None:
                break

        scroll_views = driver.find_elements(*scroll_view_locator)
        if scroll_views:
            gesture = {
                "elementId": scroll_views[0].id,
                "direction": "down",
                "percent": 0.65,
                "speed": 300,
            }
        else:
            gesture = {
                "left": int(window_size["width"] * 0.05),
                "top": int(window_size["height"] * 0.20),
                "width": int(window_size["width"] * 0.90),
                "height": int(window_size["height"] * 0.65),
                "direction": "down",
                "percent": 0.65,
                "speed": 300,
            }
        if not driver.execute_script("mobile: scrollGesture", gesture):
            break

    if selected_player is None:
        raise TimeoutException(
            "No player could be selected for the new Kabaddi raid."
        )

    selected_player_name = selected_lines[0]
    wait_until(
        driver,
        EC.element_to_be_clickable(
            (
                AppiumBy.XPATH,
                "//android.widget.Button[normalize-space(@content-desc)="
                "concat('Raid by ', %s)]"
                % _xpath_literal(selected_player_name),
            )
        ),
    ).click()
    return selected_player_name

def _select_two_raid_support_players_and_click_switch(driver):
    window_size = driver.get_window_size()
    checkbox_locator = (
        AppiumBy.CLASS_NAME,
        "android.widget.CheckBox",
    )

    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        boxes = []
        for checkbox in driver.find_elements(*checkbox_locator):
            try:
                bounds = checkbox.rect
                if (
                    checkbox.is_displayed()
                    and checkbox.is_enabled()
                    and bounds["y"] >= int(window_size["height"] * 0.15)
                    and bounds["y"] + bounds["height"]
                    <= int(window_size["height"] * 0.92)
                ):
                    boxes.append((bounds["y"], bounds["x"], checkbox))
            except StaleElementReferenceException:
                continue

        ordered_boxes = [checkbox for _y, _x, checkbox in sorted(boxes)]
        checked_boxes = [
            checkbox
            for checkbox in ordered_boxes
            if (checkbox.get_attribute("checked") or "").casefold() == "true"
        ]

        if len(checked_boxes) == 2:
            break

        selected_in_pass = 0
        for checkbox in ordered_boxes:
            if selected_in_pass + len(checked_boxes) >= 2:
                break
            try:
                if (
                    checkbox.get_attribute("checked") or ""
                ).casefold() == "true":
                    continue
                checkbox.click()
                wait_until(
                    driver,
                    lambda current_driver: (
                        checkbox.get_attribute("checked") or ""
                    ).casefold() == "true",
                    5,
                )
                selected_in_pass += 1
            except StaleElementReferenceException:
                continue

        if len(checked_boxes) + selected_in_pass >= 2:
            continue

        previous_source = driver.page_source
        driver.execute_script(
            "mobile: scrollGesture",
            {
                "left": int(window_size["width"] * 0.05),
                "top": int(window_size["height"] * 0.20),
                "width": int(window_size["width"] * 0.90),
                "height": int(window_size["height"] * 0.65),
                "direction": "down",
                "percent": 0.65,
                "speed": 300,
            },
        )
        if driver.page_source == previous_source:
            break

    checked_count = sum(
        1
        for checkbox in driver.find_elements(*checkbox_locator)
        if checkbox.is_displayed()
        and (checkbox.get_attribute("checked") or "").casefold() == "true"
    )
    if checked_count != 2:
        raise TimeoutException(
            "Exactly two Kabaddi raid support checkboxes must be selected; "
            f"found {checked_count}."
        )

    switch_locator = (
        AppiumBy.CLASS_NAME,
        "android.widget.Switch",
    )
    wait_until(
        driver,
        EC.element_to_be_clickable(switch_locator),
    ).click()

def _save_super_raid(driver):
    save_locator = (
        AppiumBy.ACCESSIBILITY_ID,
        "Save SUPER RAID · +3",
    )
    wait_until(
        driver,
        EC.element_to_be_clickable(save_locator),
    ).click()
    time.sleep(10)
    wait_until(
        driver,
        EC.invisibility_of_element_located(save_locator),
        30,
    )

def _select_five_raid_players(driver):
    checkbox_locator = (
        AppiumBy.CLASS_NAME,
        "android.widget.CheckBox",
    )
    window_height = driver.get_window_size()["height"]

    def visible_checkboxes(current_driver):
        boxes = []
        for checkbox in current_driver.find_elements(*checkbox_locator):
            try:
                bounds = checkbox.rect
                if (
                    checkbox.is_displayed()
                    and checkbox.is_enabled()
                    and bounds["y"] >= 0
                    and bounds["y"] + bounds["height"] <= window_height
                ):
                    boxes.append((bounds["y"], bounds["x"], checkbox))
            except StaleElementReferenceException:
                continue
        return [
            checkbox
            for _y, _x, checkbox in sorted(boxes)
        ]

    def selected_count(current_driver):
        return sum(
            1
            for checkbox in visible_checkboxes(current_driver)
            if (checkbox.get_attribute("checked") or "").casefold() == "true"
        )

    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        checkboxes = visible_checkboxes(driver)
        if len(checkboxes) != 5:
            raise TimeoutException(
                "Expected five visible player checkboxes; "
                f"found {len(checkboxes)}."
            )

        checked = [
            checkbox
            for checkbox in checkboxes
            if (checkbox.get_attribute("checked") or "").casefold() == "true"
        ]
        if len(checked) == 5:
            return

        next_checkbox = next(
            checkbox
            for checkbox in checkboxes
            if (checkbox.get_attribute("checked") or "").casefold() != "true"
        )
        next_checkbox.click()
        wait_until(
            driver,
            lambda current_driver: selected_count(current_driver)
            >= len(checked) + 1,
        )

    raise TimeoutException(
        "All five Kabaddi player checkboxes were not selected."
    )

def _select_unique_live_player(driver, excluded_player_names):
    excluded_names = {
        name.casefold()
        for name in excluded_player_names
    }
    window_size = driver.get_window_size()
    player_locator = (
        AppiumBy.XPATH,
        "//android.widget.ImageView[@clickable='true' "
        "and normalize-space(@content-desc)!='']",
    )
    scroll_view_locator = (
        AppiumBy.XPATH,
        "//android.widget.ScrollView[@scrollable='true']",
    )
    deadline = time.monotonic() + 60

    while time.monotonic() < deadline:
        candidates = []
        for player in driver.find_elements(*player_locator):
            try:
                description = _player_description(player)
                player_name = _player_key(description) if description else ""
                bounds = player.rect
                if (
                    player_name
                    and player_name.casefold() not in excluded_names
                    and player.is_displayed()
                    and player.is_enabled()
                    and bounds["y"] >= 0
                    and bounds["y"] + bounds["height"]
                    <= window_size["height"]
                ):
                    candidates.append((bounds["y"], bounds["x"], player, player_name))
            except StaleElementReferenceException:
                continue

        if candidates:
            _y, _x, player, player_name = sorted(candidates)[0]
            player.click()
            return player_name

        scroll_views = driver.find_elements(*scroll_view_locator)
        if scroll_views:
            gesture = {
                "elementId": scroll_views[0].id,
                "direction": "down",
                "percent": 0.65,
                "speed": 300,
            }
        else:
            gesture = {
                "left": int(window_size["width"] * 0.05),
                "top": int(window_size["height"] * 0.20),
                "width": int(window_size["width"] * 0.90),
                "height": int(window_size["height"] * 0.65),
                "direction": "down",
                "percent": 0.65,
                "speed": 300,
            }
        if not driver.execute_script("mobile: scrollGesture", gesture):
            break

    raise TimeoutException(
        "No unselected Kabaddi player was visible for card selection."
    )

def _scroll_up_gradually_until_visible(
    driver,
    locator,
    element_name,
    timeout=60,
):
    window_size = driver.get_window_size()
    scroll_view_locator = (
        AppiumBy.XPATH,
        "//android.widget.ScrollView[@scrollable='true']",
    )
    deadline = time.monotonic() + timeout

    while time.monotonic() < deadline:
        if any(
            element.is_displayed()
            for element in driver.find_elements(*locator)
        ):
            return

        scroll_views = driver.find_elements(*scroll_view_locator)
        if scroll_views:
            gesture = {
                "elementId": scroll_views[0].id,
                "direction": "up",
                "percent": 0.25,
                "speed": 300,
            }
        else:
            gesture = {
                "left": int(window_size["width"] * 0.05),
                "top": int(window_size["height"] * 0.20),
                "width": int(window_size["width"] * 0.90),
                "height": int(window_size["height"] * 0.65),
                "direction": "up",
                "percent": 0.25,
                "speed": 300,
            }
        driver.execute_script("mobile: scrollGesture", gesture)
        time.sleep(0.25)

    raise TimeoutException(
        f"{element_name} was not visible after gradually scrolling up."
    )

def _click_first_visible_by_position(driver, locator, element_name):
    window_height = driver.get_window_size()["height"]

    def first_visible(current_driver):
        candidates = []
        for element in current_driver.find_elements(*locator):
            try:
                bounds = element.rect
                if (
                    element.is_displayed()
                    and element.is_enabled()
                    and bounds["y"] >= 0
                    and bounds["y"] + bounds["height"] <= window_height
                ):
                    candidates.append((bounds["y"], bounds["x"], element))
            except StaleElementReferenceException:
                continue
        if candidates:
            return sorted(
                candidates,
                key=lambda candidate: (candidate[0], candidate[1]),
            )[0][2]
        return False

    try:
        for attempt in range(3):
            try:
                element = wait_until(driver, first_visible)
                element.click()
                return element
            except StaleElementReferenceException:
                if attempt == 2:
                    raise
    except TimeoutException as error:
        raise TimeoutException(
            f"No visible {element_name} control was found."
        ) from error
    raise TimeoutException(
        f"No visible {element_name} control was found."
    )

def _click_locator_safely(driver, locator, element_name, attempts=3):
    for attempt in range(attempts):
        try:
            element = wait_until(
                driver,
                EC.element_to_be_clickable(locator),
            )
            element.click()
            return element
        except StaleElementReferenceException:
            if attempt == attempts - 1:
                raise
    raise TimeoutException(
        f"{element_name} was not clickable after {attempts} attempts."
    )

def _click_raid_by_for_selected_player(driver, selected_player_name):
    raid_by_locator = (
        AppiumBy.XPATH,
        "//android.widget.Button[starts-with(@content-desc, 'Raid by ')]",
    )

    def matching_raid_by_button(current_driver):
        candidates = []
        expected_description = (
            "raid by " + selected_player_name
        ).casefold()
        for button in current_driver.find_elements(*raid_by_locator):
            try:
                description = (
                    button.get_attribute("contentDescription") or ""
                ).strip()
                bounds = button.rect
                if (
                    description.casefold() == expected_description
                    and button.is_displayed()
                    and button.is_enabled()
                ):
                    candidates.append((bounds["y"], bounds["x"], button))
            except StaleElementReferenceException:
                continue
        if candidates:
            return sorted(
                candidates,
                key=lambda candidate: (candidate[0], candidate[1]),
            )[0][2]
        return False

    button = wait_until(driver, matching_raid_by_button)
    button.click()

def _select_player_marked_you(driver, exclude_playing=False):
    user_description_locator = (
        AppiumBy.XPATH,
        "//*[@clickable='true' and contains(@content-desc, 'You')]",
    )
    user_label_locator = (
        AppiumBy.XPATH,
        "//*[normalize-space(@text)='You' "
        "or normalize-space(@content-desc)='You']"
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
                    line.strip().casefold() == "you"
                    for line in description.splitlines()
                )
                and not (
                    exclude_playing
                    and "they are playing" in description.casefold()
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
            "An eligible self-team player marked 'You' was not found."
        )
    raise RuntimeError("The player marked 'You' was not found.")

def _select_five_nonplaying_players(driver, select_you_first=False):
    picker_locator = (
        AppiumBy.XPATH,
        "//android.view.View[contains(@content-desc, 'Select players') "
        "and contains(@content-desc, '/ 5')]",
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
            if "/ 5" in line:
                try:
                    return int(line.split("/", 1)[0].strip())
                except ValueError as error:
                    raise RuntimeError(
                        "The selected-player count is not a valid number."
                    ) from error
        raise RuntimeError("The selected-player count was not found.")

    wait_until(driver, EC.presence_of_element_located(picker_locator))
    if selected_count() != 0:
        raise RuntimeError(
            "The player picker must start with zero selected players."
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
        raise RuntimeError("The player list could not be scrolled to the top.")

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
                or "add player" in description.casefold()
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
                    "Not enough eligible non-playing players were available "
                    "to select five."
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
                        "Player selection did not update the selected-player "
                        f"count or selected state for '{key}'. "
                        f"Previous count: {previous_count}; "
                        f"current count: {selected_count()}."
                    )
        selected_players.add(key)

    if selected_count() != 5:
        raise RuntimeError("Exactly five players could not be selected.")


class KabbadiScorePage(FootballPlayPage):
    KABBADI_CARD = (
        AppiumBy.XPATH,
        "//android.widget.ImageView[translate(@content-desc, '%s', '%s')='%s']"
        % (Texts.ASCII_UPPERCASE, Texts.ASCII_LOWERCASE, Texts.KABBADI.casefold()),
    )
    FOOTBALL_CARD = KABBADI_CARD

    def __init__(self, driver):
        super().__init__(driver)
        self.opponent_team_identifier = ""

    def open_play_now_flow(self):
        self._ensure_home_ready()
        deadline = time.monotonic() + max(self.timeout, 15)
        gender_locator = (AppiumBy.ACCESSIBILITY_ID, Texts.GENDER)
        myself_selected = False

        while time.monotonic() < deadline:
            if self.driver.find_elements(*gender_locator):
                return

            if (
                not myself_selected
                and self.driver.find_elements(*self.MYSELF_CARD)
            ):
                wait_until(
                    self.driver,
                    EC.element_to_be_clickable(self.MYSELF_CARD),
                    15,
                ).click()
                myself_selected = True

            if self.driver.find_elements(*self.PLAY_NOW_CARD):
                wait_until(
                    self.driver,
                    EC.element_to_be_clickable(self.PLAY_NOW_CARD),
                    15,
                ).click()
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

            if myself_selected:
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

            if self.driver.find_elements(*self.KABBADI_CARD):
                wait_until(
                    self.driver,
                    EC.element_to_be_clickable(self.KABBADI_CARD),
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
                    search_fields[0].send_keys(Texts.KABBADI)
                    continue

            time.sleep(0.5)

        source_path = Texts.OPEN_PLAY_TIMEOUT_HIERARCHY
        with open(source_path, "w", encoding=Texts.UTF8) as source_file:
            source_file.write(self.driver.page_source)
        raise TimeoutException(
            Texts.OPEN_PLAY_TIMEOUT.format(source_path)
        )

    def _scroll_down_until_football_found(self):
        deadline = time.monotonic() + self.timeout
        search_fields = self.driver.find_elements(
            AppiumBy.CLASS_NAME,
            "android.widget.EditText",
        )
        if not search_fields:
            raise TimeoutException(Texts.KABBADI_SEARCH_FIELD_NOT_FOUND)
        search_field = search_fields[0]
        search_field.click()
        search_field.send_keys(Texts.KABBADI)

        while time.monotonic() < deadline:
            if self.driver.find_elements(*self.KABBADI_CARD):
                return
            time.sleep(0.25)

        raise TimeoutException(Texts.KABBADI_OPTION_NOT_FOUND)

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
                _xpath_literal(team_identifier.casefold()),
            ),
        )

    def _opponent_lineup_locator(self):
        return (
            AppiumBy.XPATH,
            "//*[@clickable='true' and "
            "contains(translate(normalize-space(@content-desc), "
            "'%s', '%s'), %s) and "
            "contains(translate(normalize-space(@content-desc), "
            "'%s', '%s'), %s)]"
            % (
                Texts.ASCII_UPPERCASE,
                Texts.ASCII_LOWERCASE,
                _xpath_literal(self.opponent_team_identifier.casefold()),
                Texts.ASCII_UPPERCASE,
                Texts.ASCII_LOWERCASE,
                _xpath_literal(Texts.KABBADI.casefold()),
            ),
        )

    def prepare_match(
        self,
        opponent_team_search,
        opponent_team_identifier,
        match_duration_minutes,
        venue_search,
        venue_expected_location,
    ):
        self.opponent_team_identifier = opponent_team_identifier
        self.activate_app()
        self.open_play_now_flow()
        self.select_gender()

        own_team = self.select_team(Texts.YOUR_SIDE)
        opponent_team = self.select_team(
            Texts.OPPONENT,
            search_term=opponent_team_search,
            team_identifier=opponent_team_identifier,
        )
        self.select_player_format()
        duration = self.set_duration(match_duration_minutes)
        venue = self.select_venue(
            venue_search,
            venue_expected_location,
        )
        submitted = self.submit_match()
        return KabbadiMatchSetupResult(
            own_team,
            opponent_team,
            duration,
            venue,
            submitted,
        )

    def complete_live_score_flow(self):
        driver = self.driver
        match_page = self
        wait_until(
            driver,
            EC.visibility_of_element_located(match_page.MATCH_CONFIRMATION),
        )

        select_players_locator = (AppiumBy.ACCESSIBILITY_ID, Texts.SELECT_PLAYERS)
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
                    EC.visibility_of_element_located(match_page.MATCH_CONFIRMATION),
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
                        Texts.SELECT_PLAYERS_NOT_FOUND_BEFORE_END
                    )

        wait_until(
            driver,
            EC.visibility_of_element_located(match_page.MATCH_CONFIRMATION),
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(select_players_locator),
        ).click()

        _select_five_nonplaying_players(driver, select_you_first=True)
        wait_until(
            driver,
            EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, Texts.CONTINUE)),
        ).click()

        wait_until(
            driver,
            EC.element_to_be_clickable(
                (AppiumBy.ACCESSIBILITY_ID, Texts.SKIP_CHOOSE_CAPTAIN)
            ),
        ).click()
        captain_option_locator = (
            AppiumBy.XPATH,
            "(//android.widget.Button[@content-desc='Captain\nC'])[1]",
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(captain_option_locator),
        ).click()

        wait_until(
            driver,
            EC.element_to_be_clickable(
                (AppiumBy.ACCESSIBILITY_ID, Texts.CONFIRM_LINEUP)
            ),
        ).click()

        team_lineup_locator = self._opponent_lineup_locator()
        wait_until(
            driver,
            EC.element_to_be_clickable(team_lineup_locator),
        ).click()

        select_players_locator = (AppiumBy.ACCESSIBILITY_ID, Texts.SELECT_PLAYERS)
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
                    Texts.SELECT_PLAYERS_NOT_FOUND_BEFORE_END
                )
        else:
            raise TimeoutException(
                Texts.SELECT_PLAYERS_NOT_VISIBLE
            )

        wait_until(
            driver,
            EC.element_to_be_clickable(select_players_locator),
        ).click()

        _select_five_nonplaying_players(driver)
        wait_until(
            driver,
            EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, Texts.CONTINUE)),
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
            raise RuntimeError(
                "Go for toss is disabled because the match readiness checklist "
                "is incomplete."
            )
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

        opponent_team_locator = self._opponent_lineup_locator()
        wait_until(
            driver,
            EC.element_to_be_clickable(opponent_team_locator),
        ).click()

        court_locator = (AppiumBy.ACCESSIBILITY_ID, Texts.COURT)
        _scroll_until_visible(driver, court_locator, Texts.COURT, "up")
        wait_until(
            driver,
            EC.element_to_be_clickable(court_locator),
        ).click()

        start_playing_locator = (AppiumBy.ACCESSIBILITY_ID, Texts.START_PLAYING)
        _scroll_until_visible(driver, start_playing_locator, Texts.START_PLAYING, "down")
        wait_until(
            driver,
            EC.element_to_be_clickable(start_playing_locator),
        ).click()

        first_half_play_locator = (
            AppiumBy.XPATH,
            '//android.view.View[@content-desc="Match clock\n'
            'Not started\nNext: start the 1st Half.\n22:30"]'
            '/android.widget.Button[1]',
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(first_half_play_locator),
        ).click()

        try:
            scroll_view_locator = (
                AppiumBy.XPATH,
                "//android.widget.ScrollView[@scrollable='true']",
            )

            def scroll_down_with_retry(step_name):
                for attempt in range(1, 4):
                    scroll_view = wait_until(
                        driver,
                        EC.presence_of_element_located(scroll_view_locator),
                    )
                    try:
                        return _scroll_player_list(
                            driver,
                            scroll_view,
                            "down",
                        )
                    except StaleElementReferenceException as error:
                        if attempt == 3:
                            raise StaleElementReferenceException(
                                f"ScrollView remained stale during {step_name}."
                            ) from error
                        print(
                            f"ScrollView refreshed during {step_name}; "
                            f"reacquiring it (attempt {attempt}/3)."
                        )

            for scroll_number in range(1, 3):
                content_changed = scroll_down_with_retry(
                    f"downward scroll {scroll_number}/2"
                )
                print(
                    "Kabaddi scoring setup: completed downward scroll "
                    f"{scroll_number}/2 (content changed: {content_changed})."
                )

            raid_points_locator = (
                AppiumBy.ACCESSIBILITY_ID,
                Texts.RAID_POINTS,
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(raid_points_locator),
            ).click()
            print("Kabaddi scoring setup: clicked Raid points.")

            three_points_locator = (
                AppiumBy.ACCESSIBILITY_ID,
                Texts.THREE_POINTS,
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(three_points_locator),
            ).click()
            print("Kabaddi scoring setup: selected 3 raid points.")

            content_changed = scroll_down_with_retry(
                "final downward scroll"
            )
            print(
                "Kabaddi scoring setup: completed the final downward scroll "
                f"(content changed: {content_changed})."
            )

            save_button_locator = (
                AppiumBy.XPATH,
                "//android.widget.Button[starts-with("
                "translate(normalize-space(@content-desc), "
                "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), "
                "'save') or starts-with("
                "translate(normalize-space(@text), "
                "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), "
                "'save')]",
            )
            save_button = wait_until(
                driver,
                EC.visibility_of_element_located(save_button_locator),
            )
            save_labels = (
                save_button.get_attribute("contentDescription") or "",
                save_button.get_attribute("text") or "",
            )
            if not any(
                label.strip().casefold().startswith("save")
                for label in save_labels
            ):
                raise AssertionError(
                    "The control at the expected Save position is not a Save button."
                )

            save_button_bounds = save_button.rect
            print(
                "Verified Save button at screen position "
                f"({save_button_bounds['x']}, {save_button_bounds['y']}); "
                "clicking the visible Save control by position."
            )
            _click_first_visible_by_position(
                driver,
                save_button_locator,
                "Save button",
            )
            print("Kabaddi scoring setup: clicked Save.")
        except (
            AssertionError,
            StaleElementReferenceException,
            TimeoutException,
        ) as error:
            print(f"Kabaddi scoring setup failed after Play: {error}")
            raise

        try:
            time.sleep(5)
            print("Kabaddi empty-raid setup: waited 5 seconds after scoring Save.")

            scroll_view_locator = (
                AppiumBy.XPATH,
                "//android.widget.ScrollView[@scrollable='true']",
            )
            for attempt in range(1, 4):
                scroll_view = wait_until(
                    driver,
                    EC.presence_of_element_located(scroll_view_locator),
                )
                try:
                    scroll_changed = _scroll_player_list(
                        driver,
                        scroll_view,
                        "up",
                    )
                    break
                except StaleElementReferenceException as error:
                    if attempt == 3:
                        raise StaleElementReferenceException(
                            "ScrollView remained stale during the upward scroll."
                        ) from error
                    print(
                        "ScrollView refreshed during the upward scroll; "
                        f"reacquiring it (attempt {attempt}/3)."
                    )
            print(
                "Kabaddi empty-raid setup: completed one upward scroll "
                f"(content changed: {scroll_changed})."
            )

            empty_raid_locator = (
                AppiumBy.ACCESSIBILITY_ID,
                Texts.EMPTY_RAID,
            )
            wait_until(
                driver,
                EC.visibility_of_element_located(empty_raid_locator),
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(empty_raid_locator),
            ).click()
            print("Kabaddi empty-raid setup: clicked Empty raid.")

            time.sleep(3)
            save_empty_raid_locator = (
                AppiumBy.ACCESSIBILITY_ID,
                Texts.SAVE_EMPTY_RAID,
            )
            wait_until(
                driver,
                EC.visibility_of_element_located(save_empty_raid_locator),
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(save_empty_raid_locator),
            ).click()
            print("Kabaddi empty-raid setup: clicked Save empty raid.")

            time.sleep(3)
            caught_locator = (
                AppiumBy.ACCESSIBILITY_ID,
                Texts.CAUGHT,
            )
            wait_until(
                driver,
                EC.visibility_of_element_located(caught_locator),
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(caught_locator),
            ).click()
            print("Kabaddi caught setup: clicked Caught.")

            one_point_locator = (
                AppiumBy.ACCESSIBILITY_ID,
                Texts.ONE_POINT,
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(one_point_locator),
            ).click()
            print("Kabaddi caught setup: selected 1 point.")

            caught_save_locator = (
                AppiumBy.XPATH,
                "//android.widget.Button[starts-with("
                "translate(normalize-space(@content-desc), "
                "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), "
                "'save') or starts-with("
                "translate(normalize-space(@text), "
                "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), "
                "'save')]",
            )
            caught_save_button = wait_until(
                driver,
                EC.visibility_of_element_located(caught_save_locator),
            )
            caught_save_labels = (
                caught_save_button.get_attribute("contentDescription") or "",
                caught_save_button.get_attribute("text") or "",
            )
            if not any(
                label.strip().casefold().startswith("save")
                for label in caught_save_labels
            ):
                raise AssertionError(
                    "The control at the expected Caught Save position "
                    "is not a Save button."
                )
            caught_save_bounds = caught_save_button.rect
            print(
                "Verified Caught Save button at screen position "
                f"({caught_save_bounds['x']}, {caught_save_bounds['y']})."
            )
            _click_first_visible_by_position(
                driver,
                caught_save_locator,
                "Caught Save button",
            )
            print("Kabaddi caught setup: clicked Save.")
        except (
            AssertionError,
            StaleElementReferenceException,
            TimeoutException,
        ) as error:
            print(f"Kabaddi empty-raid/caught setup failed: {error}")
            raise

        try:
            save_button_locator = (
                AppiumBy.XPATH,
                "//android.widget.Button[starts-with("
                "translate(normalize-space(@content-desc), "
                "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), "
                "'save') or starts-with("
                "translate(normalize-space(@text), "
                "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), "
                "'save')]",
            )

            def click_save_by_position(step_name):
                save_button = wait_until(
                    driver,
                    EC.visibility_of_element_located(save_button_locator),
                )
                save_labels = (
                    save_button.get_attribute("contentDescription") or "",
                    save_button.get_attribute("text") or "",
                )
                if not any(
                    label.strip().casefold().startswith("save")
                    for label in save_labels
                ):
                    raise AssertionError(
                        f"The control for {step_name} is not a Save button."
                    )
                save_button_bounds = save_button.rect
                print(
                    f"Verified {step_name} at screen position "
                    f"({save_button_bounds['x']}, {save_button_bounds['y']})."
                )
                _click_first_visible_by_position(
                    driver,
                    save_button_locator,
                    step_name,
                )
                print(f"Kabaddi scoring setup: clicked {step_name}.")

            raider_out_locator = (
                AppiumBy.ACCESSIBILITY_ID,
                Texts.RAIDER_OUT,
            )
            wait_until(
                driver,
                EC.visibility_of_element_located(raider_out_locator),
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(raider_out_locator),
            ).click()
            print("Kabaddi scoring setup: clicked Raider out.")

            click_save_by_position("Raider out Save button")

            time.sleep(5)
            print("Kabaddi scoring setup: waited 5 seconds after Raider out.")

            raid_points_locator = (
                AppiumBy.ACCESSIBILITY_ID,
                Texts.RAID_POINTS,
            )
            wait_until(
                driver,
                EC.visibility_of_element_located(raid_points_locator),
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(raid_points_locator),
            ).click()
            print("Kabaddi scoring setup: clicked Raid points.")

            click_save_by_position("Raid points Save button")

            time.sleep(5)
            print("Kabaddi scoring setup: waited 5 seconds after Raid points.")

            all_out_locator = (
                AppiumBy.ACCESSIBILITY_ID,
                Texts.ALL_OUT_PLUS_TWO,
            )
            wait_until(
                driver,
                EC.visibility_of_element_located(all_out_locator),
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(all_out_locator),
            ).click()
            print("Kabaddi scoring setup: clicked All out +2.")
        except (
            AssertionError,
            StaleElementReferenceException,
            TimeoutException,
        ) as error:
            print(f"Kabaddi Raider out/All out setup failed: {error}")
            raise

        try:
            technical_plus_one_locator = (
                AppiumBy.XPATH,
                "(//android.widget.Button[@content-desc='Technical +1'])[1]",
            )
            window_size = driver.get_window_size()
            driver.execute_script(
                "mobile: scrollGesture",
                {
                    "left": int(window_size["width"] * 0.05),
                    "top": int(window_size["height"] * 0.20),
                    "width": int(window_size["width"] * 0.90),
                    "height": int(window_size["height"] * 0.65),
                    "direction": "down",
                    "percent": 0.80,
                },
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(technical_plus_one_locator),
            ).click()
            print("Kabaddi scoring setup: clicked the first Technical +1 button.")

            add_one_locator = (
                AppiumBy.XPATH,
                "//android.widget.Button[@content-desc='Add +1']",
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(add_one_locator),
            ).click()
            print("Kabaddi scoring setup: clicked Add +1.")

            time.sleep(5)
            print("Kabaddi scoring setup: waited 5 seconds after Add +1.")

            on_court_five_locator = (
                AppiumBy.XPATH,
                "(//android.widget.Button[@content-desc='On court 5'])[1]",
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(on_court_five_locator),
            ).click()
            print("Kabaddi scoring setup: clicked the first On court 5 button.")

            player_four_locator = (
                AppiumBy.XPATH,
                "//android.view.View[@content-desc='4']",
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(player_four_locator),
            ).click()
            print("Kabaddi scoring setup: selected player 4.")

            wait_until(
                driver,
                EC.invisibility_of_element_located(player_four_locator),
            )
            print("Kabaddi scoring setup: player selection updated.")
        except (
            AssertionError,
            StaleElementReferenceException,
            TimeoutException,
        ) as error:
            print(f"Kabaddi Technical +1/on-court player setup failed: {error}")
            raise

        try:
            timeout_locator = (
                AppiumBy.XPATH,
                "(//android.widget.Button[@content-desc='Time-out 0/2'])[1]",
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(timeout_locator),
            ).click()
            print("Kabaddi scoring setup: clicked the first Time-out 0/2 button.")

            card_locator = (
                AppiumBy.XPATH,
                "(//android.widget.Button[@content-desc='Card'])[1]",
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(card_locator),
            ).click()
            print("Kabaddi scoring setup: clicked the first Card button.")

            red_card_locator = (
                AppiumBy.XPATH,
                "(//android.view.View[starts-with(@content-desc, 'Red card')])[1]",
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(red_card_locator),
            ).click()
            print("Kabaddi scoring setup: selected Red card.")
        except (
            AssertionError,
            StaleElementReferenceException,
            TimeoutException,
        ) as error:
            print(f"Kabaddi Time-out/Red card setup failed: {error}")
            raise

        try:
            end_locator = (
                AppiumBy.XPATH,
                '//android.widget.Button[@content-desc="End"]',
            )
            print("Kabaddi second-half setup: scrolling upward until End is visible.")
            _scroll_up_gradually_until_visible(
                driver,
                end_locator,
                "End",
            )
            print("Kabaddi second-half setup: End is visible; waiting to click.")

            end_button = wait_until(
                driver,
                EC.element_to_be_clickable(end_locator),
            )
            print("Kabaddi second-half setup: End is clickable; clicking it.")
            end_button.click()
            print("Kabaddi second-half setup: clicked End.")

            end_period_locator = (
                AppiumBy.ACCESSIBILITY_ID,
                Texts.END_PERIOD,
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(end_period_locator),
            ).click()
            print("Kabaddi second-half setup: clicked End period.")

            time.sleep(10)
            print("Kabaddi second-half setup: waited 10 seconds after End period.")

            second_half_play_locator = (
                AppiumBy.XPATH,
                "(//android.view.View[starts-with(@content-desc, 'Match clock')]"
                "/android.widget.Button)[1]",
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(second_half_play_locator),
            ).click()
            print("Kabaddi second-half setup: clicked the first Match clock button.")

            player_by_player_locator = (
                AppiumBy.XPATH,
                "//android.view.View[@content-desc='Player by player']",
            )
            wait_until(
                driver,
                EC.visibility_of_element_located(player_by_player_locator),
            )
            print("Kabaddi second-half setup: second-half screen loaded.")
            wait_until(
                driver,
                EC.element_to_be_clickable(player_by_player_locator),
            ).click()
            print("Kabaddi second-half setup: opened Player by player.")

            use_players_locator = (
                AppiumBy.XPATH,
                "//android.widget.Button[@content-desc='Use players']",
            )
            wait_until(
                driver,
                EC.visibility_of_element_located(use_players_locator),
            )
            print("Kabaddi second-half setup: Player by player section loaded.")
            wait_until(
                driver,
                EC.element_to_be_clickable(use_players_locator),
            ).click()
            print("Kabaddi second-half setup: clicked Use players.")
        except (
            AssertionError,
            StaleElementReferenceException,
            TimeoutException,
        ) as error:
            print(f"Kabaddi End period/second-half setup failed: {error}")
            raise

        try:
            scroll_view_locator = (
                AppiumBy.XPATH,
                "//android.widget.ScrollView[@scrollable='true']",
            )
            wait_until(
                driver,
                EC.presence_of_element_located(scroll_view_locator),
            )
            print("Kabaddi player verification: player selection screen loaded.")

            for scroll_number in range(1, 3):
                scroll_view = wait_until(
                    driver,
                    EC.presence_of_element_located(scroll_view_locator),
                )
                content_changed = _scroll_player_list(
                    driver,
                    scroll_view,
                    "down",
                )
                print(
                    "Kabaddi player verification: completed downward scroll "
                    f"{scroll_number}/2 (content changed: {content_changed})."
                )
        except (
            AssertionError,
            StaleElementReferenceException,
            TimeoutException,
        ) as error:
            print(f"Kabaddi player two-scroll setup failed: {error}")
            raise

        try:
            player_locator = (
                AppiumBy.XPATH,
                "(//android.widget.ImageView"
                "[@clickable='true' and @content-desc])[1]",
            )
            selected_player = wait_until(
                driver,
                EC.element_to_be_clickable(player_locator),
            )
            selected_player_name = _player_key(
                _player_description(selected_player)
            )
            if not selected_player_name:
                raise AssertionError(
                    Texts.PLAYER_WITHOUT_ACCESSIBLE_NAME
                )
            selected_player.click()
            print(
                "Kabaddi raid setup: clicked the player at the expected position."
            )

            print(
                "Kabaddi raid setup: waiting for the Raid button for "
                f"{selected_player_name}."
            )
            _click_raid_by_for_selected_player(driver, selected_player_name)
            print(
                "Kabaddi raid setup: clicked the positionally matched Raid button."
            )
        except (
            AssertionError,
            StaleElementReferenceException,
            TimeoutException,
        ) as error:
            print(f"Kabaddi player selection/Raid setup failed: {error}")
            raise

        try:
            first_player_locator = (
                AppiumBy.XPATH,
                "(//android.widget.CheckBox[@content-desc])[1]",
            )
            second_player_locator = (
                AppiumBy.XPATH,
                "(//android.widget.CheckBox[@content-desc])[2]",
            )

            def checkbox_is_checked(locator):
                def is_checked(current_driver):
                    checkboxes = current_driver.find_elements(*locator)
                    return bool(checkboxes) and (
                        (checkboxes[0].get_attribute("checked") or "").casefold()
                        == "true"
                    )

                return is_checked

            wait_until(
                driver,
                EC.element_to_be_clickable(first_player_locator),
            ).click()
            print("Kabaddi player setup: clicked the first player checkbox.")
            wait_until(
                driver,
                checkbox_is_checked(first_player_locator),
            )
            print("Kabaddi player setup: first player selection updated.")

            wait_until(
                driver,
                EC.element_to_be_clickable(second_player_locator),
            ).click()
            print("Kabaddi player setup: clicked the second player checkbox.")
            wait_until(
                driver,
                checkbox_is_checked(second_player_locator),
            )
            print("Kabaddi player setup: second player selection updated.")
        except (
            AssertionError,
            StaleElementReferenceException,
            TimeoutException,
        ) as error:
            print(f"Kabaddi additional player selection failed: {error}")
            raise

        try:
            save_raid_locator = (
                AppiumBy.XPATH,
                "//android.widget.Button[starts-with(@content-desc, 'Save raid')]",
            )
            _click_first_visible_by_position(
                driver,
                save_raid_locator,
                "Save raid button",
            )
            print("Kabaddi raid setup: clicked the first visible Save raid button.")
            wait_until(
                driver,
                EC.invisibility_of_element_located(save_raid_locator),
            )
            print("Kabaddi raid setup: raid saved and screen updated.")

            next_player_locator = (
                AppiumBy.XPATH,
                "(//android.widget.ImageView"
                "[@clickable='true' and @content-desc])[1]",
            )
            next_player_name = None
            for attempt in range(3):
                try:
                    next_player = wait_until(
                        driver,
                        EC.element_to_be_clickable(next_player_locator),
                    )
                    next_player_name = _player_key(
                        _player_description(next_player)
                    )
                    if next_player_name:
                        break
                except StaleElementReferenceException:
                    if attempt == 2:
                        raise
            if not next_player_name:
                raise AssertionError(
                    Texts.NEXT_PLAYER_WITHOUT_ACCESSIBLE_NAME
                )
            _click_locator_safely(
                driver,
                next_player_locator,
                "next player",
            )
            print(
                "Kabaddi raid setup: clicked the next player at the expected position."
            )

            raid_button_locator = (
                AppiumBy.XPATH,
                "//android.widget.Button[starts-with(@content-desc, 'Raid by ')]",
            )
            wait_until(
                driver,
                EC.visibility_of_element_located(raid_button_locator),
            )
            print(
                "Kabaddi raid setup: next player selection updated for "
                f"{next_player_name}."
            )
            _click_raid_by_for_selected_player(driver, next_player_name)
            print(
                "Kabaddi raid setup: clicked the positionally matched Raid button "
                f"for {next_player_name}."
            )
        except (
            AssertionError,
            StaleElementReferenceException,
            TimeoutException,
        ) as error:
            print(f"Kabaddi save raid/next raider setup failed: {error}")
            raise

        try:
            tackled_locator = (AppiumBy.ACCESSIBILITY_ID, Texts.TACKLED)
            wait_until(
                driver,
                EC.element_to_be_clickable(tackled_locator),
            ).click()
            print("Kabaddi tackle setup: clicked Tackled.")

            player_option_locator = (
                AppiumBy.XPATH,
                "(//android.widget.RadioButton[@content-desc])[1]",
            )
            wait_until(
                driver,
                EC.presence_of_element_located(player_option_locator),
            )
            print("Kabaddi tackle setup: player selection options appeared.")
            _click_first_visible_by_position(
                driver,
                player_option_locator,
                "tackle player option",
            )
            print("Kabaddi tackle setup: selected the player at the expected position.")

            def selection_updated(element_locator):
                def is_selected(current_driver):
                    elements = current_driver.find_elements(*element_locator)
                    if not elements:
                        return False
                    return any(
                        (element.get_attribute(attribute) or "").casefold()
                        == "true"
                        for attribute in ("checked", "selected")
                        for element in elements
                    )

                return is_selected

            wait_until(
                driver,
                selection_updated(player_option_locator),
            )
            print("Kabaddi tackle setup: player selection updated.")

            bonus_switch_locator = (
                AppiumBy.XPATH,
                "(//android.widget.Switch[@content-desc])[1]",
            )
            wait_until(
                driver,
                EC.presence_of_element_located(bonus_switch_locator),
            )
            _click_first_visible_by_position(
                driver,
                bonus_switch_locator,
                "Bonus before the tackle switch",
            )
            print("Kabaddi tackle setup: selected Bonus before the tackle.")
            wait_until(
                driver,
                selection_updated(bonus_switch_locator),
            )
            print("Kabaddi tackle setup: bonus selection updated.")

            save_tackle_locator = (
                AppiumBy.XPATH,
                "//android.widget.Button[starts-with(@content-desc, 'Save tackle')]",
            )
            _click_first_visible_by_position(
                driver,
                save_tackle_locator,
                "Save tackle button",
            )
            print("Kabaddi tackle setup: clicked Save tackle.")
            wait_until(
                driver,
                EC.invisibility_of_element_located(save_tackle_locator),
            )
            print("Kabaddi tackle setup: tackle saved and screen updated.")
        except (
            AssertionError,
            StaleElementReferenceException,
            TimeoutException,
        ) as error:
            print(f"Kabaddi tackle/bonus setup failed: {error}")
            raise

        try:
            next_player_locator = (
                AppiumBy.XPATH,
                "(//android.widget.ImageView"
                "[@clickable='true' and @content-desc])[1]",
            )
            next_player_name = None
            for attempt in range(3):
                try:
                    next_player = wait_until(
                        driver,
                        EC.element_to_be_clickable(next_player_locator),
                    )
                    next_player_name = _player_key(
                        _player_description(next_player)
                    )
                    if next_player_name:
                        break
                except StaleElementReferenceException:
                    if attempt == 2:
                        raise
            if not next_player_name:
                raise AssertionError(
                    Texts.NEXT_PLAYER_WITHOUT_ACCESSIBLE_NAME
                )
            _click_locator_safely(
                driver,
                next_player_locator,
                "next player",
            )
            print(
                "Kabaddi raid setup: selected the next player at the expected "
                f"position ({next_player_name})."
            )

            raid_by_locator = (
                AppiumBy.XPATH,
                "//android.widget.Button[starts-with(@content-desc, 'Raid by ')]",
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(raid_by_locator),
            )
            _click_first_visible_by_position(
                driver,
                raid_by_locator,
                "Raid by player button",
            )
            print(
                "Kabaddi raid setup: clicked the Raid by button at the expected "
                "position."
            )

            raider_out_locator = (
                AppiumBy.XPATH,
                "//android.view.View[starts-with(@content-desc, 'Raider out')]",
            )
            _click_first_visible_by_position(
                driver,
                raider_out_locator,
                "Raider out button",
            )
            print("Kabaddi raid setup: clicked Raider out.")

            time_up_locator = (
                AppiumBy.XPATH,
                "//android.widget.Button[starts-with(@content-desc, 'Time up')]",
            )
            _click_first_visible_by_position(
                driver,
                time_up_locator,
                "Time up button",
            )
            print("Kabaddi raid setup: clicked Time up.")
        except (
            AssertionError,
            StaleElementReferenceException,
            TimeoutException,
        ) as error:
            print(f"Kabaddi next player/Raider out/Time up setup failed: {error}")
            raise

        try:
            additional_raider_out_locator = (
                AppiumBy.XPATH,
                "//android.widget.Button[starts-with(@content-desc, 'Raider out')]",
            )
            _click_first_visible_by_position(
                driver,
                additional_raider_out_locator,
                "additional Raider out button",
            )
            print("Kabaddi raid setup: clicked the additional Raider out button.")

            charan_player_locator = (
                AppiumBy.XPATH,
                "//android.widget.ImageView"
                "[@clickable='true' and @content-desc]",
            )
            _click_first_visible_by_position(
                driver,
                charan_player_locator,
                "next player",
            )
            print(
                "Kabaddi raid setup: clicked the player at the expected position."
            )

            charan_raid_by_locator = (
                AppiumBy.XPATH,
                "//android.widget.Button[starts-with(@content-desc, 'Raid by ')]",
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(charan_raid_by_locator),
            )
            _click_first_visible_by_position(
                driver,
                charan_raid_by_locator,
                "next player's Raid by button",
            )
            print(
                "Kabaddi raid setup: clicked the next player's Raid by button."
            )
        except (
            AssertionError,
            StaleElementReferenceException,
            TimeoutException,
        ) as error:
            print(f"Kabaddi additional Raider out/player/Raid setup failed: {error}")
            raise

        try:
            empty_locator = (AppiumBy.ACCESSIBILITY_ID, Texts.EMPTY)
            wait_until(
                driver,
                EC.element_to_be_clickable(empty_locator),
            ).click()
            print("Kabaddi empty-raid setup: clicked Empty.")

            record_empty_raid_locator = (
                AppiumBy.ACCESSIBILITY_ID,
                Texts.RECORD_EMPTY_RAID,
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(record_empty_raid_locator),
            ).click()
            print("Kabaddi empty-raid setup: clicked Record empty raid.")

            empty_raid_player_locator = (
                AppiumBy.XPATH,
                "//android.widget.ImageView"
                "[@clickable='true' and @content-desc]",
            )
            _click_first_visible_by_position(
                driver,
                empty_raid_player_locator,
                "empty-raid player",
            )
            print(
                "Kabaddi empty-raid setup: clicked the player at the expected "
                "position."
            )

            empty_raid_by_locator = (
                AppiumBy.XPATH,
                "//android.widget.Button[starts-with(@content-desc, 'Raid by ')]",
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(empty_raid_by_locator),
            )
            _click_first_visible_by_position(
                driver,
                empty_raid_by_locator,
                "empty-raid Raid by button",
            )
            print(
                "Kabaddi empty-raid setup: clicked the Raid by button at the "
                "expected position."
            )
        except (
            AssertionError,
            StaleElementReferenceException,
            TimeoutException,
        ) as error:
            print(f"Kabaddi Empty/Raid by setup failed: {error}")
            raise

        try:
            player_checkbox_locators = [
                (
                    AppiumBy.XPATH,
                    "(//android.widget.CheckBox[@content-desc])[1]",
                ),
                (
                    AppiumBy.XPATH,
                    "(//android.widget.CheckBox[@content-desc])[2]",
                ),
                (
                    AppiumBy.XPATH,
                    "(//android.widget.CheckBox[@content-desc])[3]",
                ),
            ]
            player_position_names = ("first", "second", "third")

            def control_is_selected(locator):
                def is_selected(current_driver):
                    elements = current_driver.find_elements(*locator)
                    return any(
                        (element.get_attribute(attribute) or "").casefold()
                        == "true"
                        for attribute in ("checked", "selected")
                        for element in elements
                    )

                return is_selected

            for player_position, player_locator in zip(
                player_position_names,
                player_checkbox_locators,
            ):
                wait_until(
                    driver,
                    EC.element_to_be_clickable(player_locator),
                ).click()
                print(
                    "Kabaddi SUPER RAID setup: clicked the "
                    f"{player_position} player checkbox."
                )
                wait_until(
                    driver,
                    control_is_selected(player_locator),
                )
                print(
                    "Kabaddi SUPER RAID setup: "
                    f"{player_position} player selection updated."
                )

            bonus_point_switch_locator = (
                AppiumBy.XPATH,
                "(//android.widget.Switch[@content-desc])[1]",
            )
            _click_first_visible_by_position(
                driver,
                bonus_point_switch_locator,
                "Bonus point switch",
            )
            print("Kabaddi SUPER RAID setup: clicked Bonus point.")
            wait_until(
                driver,
                control_is_selected(bonus_point_switch_locator),
            )
            print("Kabaddi SUPER RAID setup: Bonus point selection updated.")

            save_super_raid_locator = (
                AppiumBy.XPATH,
                "//android.widget.Button[starts-with("
                "@content-desc, 'Save SUPER RAID')]",
            )
            _click_first_visible_by_position(
                driver,
                save_super_raid_locator,
                "Save SUPER RAID button",
            )
            print("Kabaddi SUPER RAID setup: clicked Save SUPER RAID.")

            time.sleep(5)
            print(
                "Kabaddi SUPER RAID setup: waited 5 seconds for the popup."
            )

            all_out_locator = (
                AppiumBy.ACCESSIBILITY_ID,
                Texts.ALL_OUT_PLUS_TWO,
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(all_out_locator),
            ).click()
            print("Kabaddi SUPER RAID setup: clicked All out +2.")
        except (
            AssertionError,
            StaleElementReferenceException,
            TimeoutException,
        ) as error:
            print(f"Kabaddi SUPER RAID/All out setup failed: {error}")
            raise

        try:
            two_points_locator = (AppiumBy.ACCESSIBILITY_ID, Texts.TWO_POINTS)
            wait_until(
                driver,
                EC.element_to_be_clickable(two_points_locator),
            ).click()
            print("Kabaddi bonus setup: clicked 2 points.")

            time.sleep(5)
            print("Kabaddi bonus setup: waited 5 seconds after 2 points.")

            one_point_locator = (AppiumBy.ACCESSIBILITY_ID, Texts.ONE_POINT)
            wait_until(
                driver,
                EC.element_to_be_clickable(one_point_locator),
            ).click()
            print("Kabaddi bonus setup: clicked 1 point.")

            charan_player_locator = (
                AppiumBy.XPATH,
                "//android.widget.ImageView"
                "[@clickable='true' and @content-desc]",
            )
            _click_first_visible_by_position(
                driver,
                charan_player_locator,
                "player for bonus setup",
            )
            print(
                "Kabaddi bonus setup: clicked the player at the expected position."
            )

            green_card_plus_locator = (
                AppiumBy.XPATH,
                "//android.widget.FrameLayout[@resource-id='android:id/content']"
                "/android.widget.FrameLayout/android.widget.FrameLayout"
                "/android.view.View/android.view.View/android.view.View[2]"
                "/android.view.View/android.view.View[4]"
                "/android.widget.Button[2]",
            )
            _click_first_visible_by_position(
                driver,
                green_card_plus_locator,
                "green-card plus button",
            )
            print("Kabaddi bonus setup: clicked the plus icon on the green card.")

            sandeep_player_locator = (
                AppiumBy.XPATH,
                "(//android.widget.ImageView"
                "[@clickable='true' and @content-desc])[2]",
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(sandeep_player_locator),
            )
            _click_locator_safely(
                driver,
                sandeep_player_locator,
                "Sandeep player",
            )
            print("Kabaddi bonus setup: clicked the Sandeep player position.")

            yellow_card_plus_locator = (
                AppiumBy.XPATH,
                "//android.widget.FrameLayout[@resource-id='android:id/content']"
                "/android.widget.FrameLayout/android.widget.FrameLayout"
                "/android.view.View/android.view.View/android.view.View[2]"
                "/android.view.View/android.view.View[4]"
                "/android.widget.Button[4]",
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(yellow_card_plus_locator),
            )
            _click_first_visible_by_position(
                driver,
                yellow_card_plus_locator,
                "yellow-card plus button",
            )
            print("Kabaddi bonus setup: clicked the plus icon on the yellow card.")

            user191_player_locator = (
                AppiumBy.XPATH,
                "(//android.widget.ImageView"
                "[@clickable='true' and @content-desc])[4]",
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(user191_player_locator),
            )
            _click_locator_safely(
                driver,
                user191_player_locator,
                "user191 player position",
            )
            print("Kabaddi bonus setup: clicked the user191 player position.")

            red_card_plus_locator = (
                AppiumBy.XPATH,
                "//android.widget.FrameLayout[@resource-id='android:id/content']"
                "/android.widget.FrameLayout/android.widget.FrameLayout"
                "/android.view.View/android.view.View/android.view.View[2]"
                "/android.view.View/android.view.View[4]"
                "/android.widget.Button[6]",
            )
            wait_until(
                driver,
                EC.element_to_be_clickable(red_card_plus_locator),
            )
            _click_first_visible_by_position(
                driver,
                red_card_plus_locator,
                "red-card plus button",
            )
            print("Kabaddi bonus setup: clicked the plus icon on the red card.")
        except (
            AssertionError,
            StaleElementReferenceException,
            TimeoutException,
        ) as error:
            print(f"Kabaddi +2/+1/card setup failed: {error}")
            raise
