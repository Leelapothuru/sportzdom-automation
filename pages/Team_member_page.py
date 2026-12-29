import random
import time

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.support import expected_conditions as EC

from pages.My_matches_page import MyMatchesPage
from pages.Pages_my_teams import MyTeamsPage
from utils.team_member_texts import TeamMemberTexts as Texts
from utils.waits import wait_until


YOUR_SQUADS_LOCATOR = (AppiumBy.ACCESSIBILITY_ID, Texts.YOUR_SQUADS)
CLICKABLE_VIEWS_LOCATOR = (
    AppiumBy.XPATH,
    "//android.view.View[@clickable='true' and @enabled='true']",
)
TEAM_CARD_MIN_WIDTH_RATIO = 0.65
ADMIN_IMAGE_CANDIDATES_LOCATOR = (
    AppiumBy.XPATH,
    "//android.widget.ImageView",
)
VIEW_STATS_LOCATOR = (
    AppiumBy.ACCESSIBILITY_ID,
    Texts.FULL_STATS,
)
LEADERBOARD_TAB_LOCATOR = (
    AppiumBy.XPATH,
    '//android.view.View[@content-desc="%s"]'
    % Texts.LEADERBOARD_ACCESSIBILITY_DESCRIPTION,
)
CLOSE_STATS_LOCATOR = (
    AppiumBy.XPATH,
    '//android.widget.Button[@content-desc="%s"]' % Texts.CLOSE,
)
ADMIN_TAB_LOCATOR = (
    AppiumBy.XPATH,
    '//android.widget.Button[@content-desc="%s"]' % Texts.ADMIN,
)
VIEW_STATS_BUTTON_LOCATOR = (
    AppiumBy.ACCESSIBILITY_ID,
    Texts.VIEW_STATS,
)
MAKE_ADMIN_LOCATOR = (
    AppiumBy.ACCESSIBILITY_ID,
    Texts.MAKE_ADMIN,
)
REMOVE_FROM_TEAM_LOCATOR = (
    AppiumBy.ACCESSIBILITY_ID,
    Texts.REMOVE_FROM_TEAM,
)
REMOVE_CONFIRM_LOCATOR = (
    AppiumBy.ACCESSIBILITY_ID,
    Texts.REMOVE,
)
MEMBER_TAB_LOCATOR = (
    AppiumBy.ACCESSIBILITY_ID,
    Texts.MEMBER,
)
LEAVE_TEAM_LOCATOR = (
    AppiumBy.ACCESSIBILITY_ID,
    Texts.LEAVE_TEAM,
)
LEAVE_CONFIRM_LOCATOR = (
    AppiumBy.ACCESSIBILITY_ID,
    Texts.LEAVE,
)
ALL_TAB_LOCATOR = (
    AppiumBy.ACCESSIBILITY_ID,
    Texts.ALL,
)
MEMBER_IMAGE_ROWS_LOCATOR = (
    AppiumBy.CLASS_NAME,
    "android.widget.ImageView",
)


def _second_team_tab_in_display_order(driver):
    visible_tabs = []
    for tab in driver.find_elements(*MyTeamsPage.TEAM_DETAIL_TABS):
        try:
            if not tab.is_displayed() or not tab.is_enabled():
                continue
            bounds = tab.rect
            if bounds["width"] > 0 and bounds["height"] > 0:
                visible_tabs.append(
                    (
                        bounds["y"],
                        bounds["x"],
                        bounds["width"],
                        bounds["height"],
                        tab,
                    )
                )
        except StaleElementReferenceException:
            continue

    if not visible_tabs:
        return False

    visible_tabs.sort(key=lambda item: (item[0], item[1]))
    first_tab = visible_tabs[0]
    first_tab_bottom = first_tab[0] + first_tab[3]
    same_row = []
    for tab in visible_tabs:
        tab_bottom = tab[0] + tab[3]
        vertical_overlap = max(
            0,
            min(first_tab_bottom, tab_bottom)
            - max(first_tab[0], tab[0]),
        )
        if vertical_overlap >= min(first_tab[3], tab[3]) * 0.5:
            same_row.append(tab)

    same_row.sort(key=lambda item: item[1])
    return same_row[1][4] if len(same_row) > 1 else False


def _completed_match_tab_by_position(driver):
    upcoming_tabs = [
        element
        for element in driver.find_elements(*UPCOMING_TAB_LOCATOR)
        if _is_visible_and_enabled(element)
    ]
    if not upcoming_tabs:
        return False

    try:
        upcoming_bounds = upcoming_tabs[0].rect
    except StaleElementReferenceException:
        return False

    upcoming_center_x = upcoming_bounds["x"] + upcoming_bounds["width"] / 2
    tabs_to_the_right = []
    for element in driver.find_elements(*CLICKABLE_VIEWS_LOCATOR):
        try:
            if not _is_visible_and_enabled(element):
                continue
            bounds = element.rect
            if (
                bounds["width"] <= 0
                or bounds["height"] <= 0
                or bounds["height"] > upcoming_bounds["height"] * 1.5
                or not _same_horizontal_row(
                    upcoming_bounds,
                    bounds,
                )
                or bounds["x"]
                < upcoming_bounds["x"] + upcoming_bounds["width"] * 0.5
            ):
                continue

            center_x = bounds["x"] + bounds["width"] / 2
            if center_x > upcoming_center_x:
                tabs_to_the_right.append((bounds["x"], element))
        except StaleElementReferenceException:
            continue

    tabs_to_the_right.sort(key=lambda item: item[0])
    return tabs_to_the_right[1][1] if len(tabs_to_the_right) > 1 else False


def _first_team_card_below_your_squads(driver):
    section = driver.find_element(*YOUR_SQUADS_LOCATOR)
    if not section.is_displayed():
        return False

    section_bottom = section.rect["y"] + section.rect["height"]
    scroll_view = driver.find_element(*MyTeamsPage.TEAM_LIST_SCROLL_VIEW)
    scroll_bounds = scroll_view.rect
    minimum_width = scroll_bounds["width"] * TEAM_CARD_MIN_WIDTH_RATIO
    scroll_right = scroll_bounds["x"] + scroll_bounds["width"]
    candidates = []

    for element in driver.find_elements(*CLICKABLE_VIEWS_LOCATOR):
        try:
            if not element.is_displayed() or not element.is_enabled():
                continue
            bounds = element.rect
        except StaleElementReferenceException:
            continue

        element_right = bounds["x"] + bounds["width"]
        if (
            bounds["y"] >= section_bottom
            and bounds["width"] >= minimum_width
            and bounds["x"] >= scroll_bounds["x"]
            and element_right <= scroll_right
        ):
            candidates.append(
                (bounds["y"], -bounds["width"] * bounds["height"], element)
            )

    if candidates:
        return min(candidates, key=lambda candidate: candidate[:2])[2]
    return False


def _first_admin_team_container(driver):
    scroll_view = driver.find_element(*MyTeamsPage.TEAM_LIST_SCROLL_VIEW)
    if not scroll_view.is_displayed():
        return False

    scroll_bounds = scroll_view.rect
    min_y = scroll_bounds["y"]
    scroll_right = scroll_bounds["x"] + scroll_bounds["width"]
    scroll_bottom = scroll_bounds["y"] + scroll_bounds["height"]
    minimum_width = scroll_bounds["width"] * TEAM_CARD_MIN_WIDTH_RATIO

    for admin_tab in driver.find_elements(*ADMIN_TAB_LOCATOR):
        try:
            if admin_tab.is_displayed():
                tab_bounds = admin_tab.rect
                min_y = max(min_y, tab_bounds["y"] + tab_bounds["height"])
        except StaleElementReferenceException:
            continue

    candidates = []
    for element in driver.find_elements(*CLICKABLE_VIEWS_LOCATOR):
        try:
            if not element.is_displayed() or not element.is_enabled():
                continue
            description = (
                element.get_attribute("content-desc")
                or element.get_attribute("contentDescription")
                or ""
            ).strip()
            if description.casefold() == Texts.VIEW_SQUAD:
                continue
            bounds = element.rect
        except StaleElementReferenceException:
            continue

        element_right = bounds["x"] + bounds["width"]
        if (
            bounds["y"] >= min_y
            and bounds["y"] < scroll_bottom
            and bounds["width"] >= minimum_width
            and bounds["height"] > 0
            and bounds["x"] >= scroll_bounds["x"]
            and element_right <= scroll_right
        ):
            candidates.append(
                (bounds["y"], -bounds["width"] * bounds["height"], element)
            )

    if candidates:
        return min(candidates, key=lambda candidate: candidate[:2])[2]
    return False


PLAYERS_SECTION_LOCATOR = (
    AppiumBy.XPATH,
    "//android.view.View[starts-with("
    "translate(normalize-space(@content-desc), "
    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), "
    "'%s')]" % Texts.PLAYERS_SECTION,
)
FIRST_PLAYER_ROW_BUTTON_XPATH = "./android.view.View[1]/android.widget.Button"
ANY_DESCENDANT_BUTTON_XPATH = ".//android.widget.Button"


def _first_player_more_button(driver):
    sections = []
    for section in driver.find_elements(*PLAYERS_SECTION_LOCATOR):
        try:
            if not section.is_displayed():
                continue
            bounds = section.rect
            if bounds["width"] > 0 and bounds["height"] > 0:
                sections.append((bounds["y"], bounds["x"], bounds, section))
        except StaleElementReferenceException:
            continue

    if not sections:
        return False

    _, _, section_bounds, section = min(sections, key=lambda item: item[:2])

    for button_xpath in (
        FIRST_PLAYER_ROW_BUTTON_XPATH,
        ANY_DESCENDANT_BUTTON_XPATH,
    ):
        nested_buttons = []
        for button in section.find_elements(AppiumBy.XPATH, button_xpath):
            try:
                if not button.is_displayed() or not button.is_enabled():
                    continue
                bounds = button.rect
                if bounds["width"] > 0 and bounds["height"] > 0:
                    nested_buttons.append((bounds["y"], -bounds["x"], button))
            except StaleElementReferenceException:
                continue
        if nested_buttons:
            return min(nested_buttons, key=lambda item: item[:2])[2]

    buttons_below = []
    for button in driver.find_elements(
        AppiumBy.CLASS_NAME,
        "android.widget.Button",
    ):
        try:
            if not button.is_displayed() or not button.is_enabled():
                continue
            bounds = button.rect
            if (
                bounds["width"] > 0
                and bounds["height"] > 0
                and bounds["y"] >= section_bounds["y"]
                and bounds["x"] >= section_bounds["x"]
            ):
                buttons_below.append((bounds["y"], -bounds["x"], button))
        except StaleElementReferenceException:
            continue

    if buttons_below:
        return min(buttons_below, key=lambda item: item[:2])[2]
    return False


def _first_member_team_container(driver):
    scroll_view = driver.find_element(*MyTeamsPage.TEAM_LIST_SCROLL_VIEW)
    if not scroll_view.is_displayed():
        return False

    scroll_bounds = scroll_view.rect
    min_y = scroll_bounds["y"]
    scroll_right = scroll_bounds["x"] + scroll_bounds["width"]
    scroll_bottom = scroll_bounds["y"] + scroll_bounds["height"]
    minimum_width = scroll_bounds["width"] * TEAM_CARD_MIN_WIDTH_RATIO

    for member_tab in driver.find_elements(*MEMBER_TAB_LOCATOR):
        try:
            if member_tab.is_displayed():
                tab_bounds = member_tab.rect
                min_y = max(min_y, tab_bounds["y"] + tab_bounds["height"])
        except StaleElementReferenceException:
            continue

    candidates = []
    for element in driver.find_elements(*CLICKABLE_VIEWS_LOCATOR):
        try:
            if not element.is_displayed() or not element.is_enabled():
                continue
            description = (
                element.get_attribute("content-desc")
                or element.get_attribute("contentDescription")
                or ""
            ).strip()
            if description.casefold() == Texts.VIEW_SQUAD:
                continue
            bounds = element.rect
        except StaleElementReferenceException:
            continue

        element_right = bounds["x"] + bounds["width"]
        if (
            bounds["y"] >= min_y
            and bounds["y"] < scroll_bottom
            and bounds["width"] >= minimum_width
            and bounds["height"] > 0
            and bounds["x"] >= scroll_bounds["x"]
            and element_right <= scroll_right
        ):
            candidates.append(
                (bounds["y"], -bounds["width"] * bounds["height"], element)
            )

    if candidates:
        return min(candidates, key=lambda candidate: candidate[:2])[2]
    return False


def _first_all_team_container(driver):
    scroll_view = driver.find_element(*MyTeamsPage.TEAM_LIST_SCROLL_VIEW)
    if not scroll_view.is_displayed():
        return False

    scroll_bounds = scroll_view.rect
    min_y = scroll_bounds["y"]
    scroll_right = scroll_bounds["x"] + scroll_bounds["width"]
    scroll_bottom = scroll_bounds["y"] + scroll_bounds["height"]
    minimum_width = scroll_bounds["width"] * TEAM_CARD_MIN_WIDTH_RATIO

    for all_tab in driver.find_elements(*ALL_TAB_LOCATOR):
        try:
            if all_tab.is_displayed():
                tab_bounds = all_tab.rect
                min_y = max(min_y, tab_bounds["y"] + tab_bounds["height"])
        except StaleElementReferenceException:
            continue

    candidates = []
    for element in driver.find_elements(*CLICKABLE_VIEWS_LOCATOR):
        try:
            if not element.is_displayed() or not element.is_enabled():
                continue
            description = (
                element.get_attribute("content-desc")
                or element.get_attribute("contentDescription")
                or ""
            ).strip()
            if description.casefold() == Texts.VIEW_SQUAD:
                continue
            bounds = element.rect
        except StaleElementReferenceException:
            continue

        element_right = bounds["x"] + bounds["width"]
        if (
            bounds["y"] >= min_y
            and bounds["y"] < scroll_bottom
            and bounds["width"] >= minimum_width
            and bounds["height"] > 0
            and bounds["x"] >= scroll_bounds["x"]
            and element_right <= scroll_right
        ):
            candidates.append(
                (bounds["y"], -bounds["width"] * bounds["height"], element)
            )

    if candidates:
        return min(candidates, key=lambda candidate: candidate[:2])[2]
    return False


def _first_admin_image_below_tabs(driver):
    visible_tabs = []
    for tab in driver.find_elements(*MyTeamsPage.TEAM_DETAIL_TABS):
        try:
            if not tab.is_displayed() or not tab.is_enabled():
                continue
            bounds = tab.rect
            if bounds["width"] > 0 and bounds["height"] > 0:
                visible_tabs.append(
                    (
                        bounds["y"],
                        bounds["x"],
                        bounds["width"],
                        bounds["height"],
                    )
                )
        except StaleElementReferenceException:
            continue

    if not visible_tabs:
        return False

    visible_tabs.sort(key=lambda item: (item[0], item[1]))
    first_tab = visible_tabs[0]
    first_tab_bottom = first_tab[0] + first_tab[3]
    tab_row_bottom = max(
        tab[0] + tab[3]
        for tab in visible_tabs
        if max(
            0,
            min(first_tab_bottom, tab[0] + tab[3])
            - max(first_tab[0], tab[0]),
        )
        >= min(first_tab[3], tab[3]) * 0.5
    )

    scroll_view = driver.find_element(*MyTeamsPage.TEAM_LIST_SCROLL_VIEW)
    scroll_bounds = scroll_view.rect
    scroll_right = scroll_bounds["x"] + scroll_bounds["width"]
    candidates = []

    for element in driver.find_elements(*ADMIN_IMAGE_CANDIDATES_LOCATOR):
        try:
            if not element.is_displayed() or not element.is_enabled():
                continue
            bounds = element.rect
        except StaleElementReferenceException:
            continue

        element_right = bounds["x"] + bounds["width"]
        if (
            bounds["y"] >= tab_row_bottom
            and bounds["width"] > 0
            and bounds["height"] > 0
            and bounds["x"] >= scroll_bounds["x"]
            and element_right <= scroll_right
        ):
            candidates.append((bounds["y"], bounds["x"], element))

    if candidates:
        return min(candidates, key=lambda candidate: candidate[:2])[2]
    return False


def _leaderboard_tab(driver):
    for tab in driver.find_elements(*LEADERBOARD_TAB_LOCATOR):
        try:
            if tab.is_displayed() and tab.is_enabled():
                bounds = tab.rect
                if bounds["width"] > 0 and bounds["height"] > 0:
                    return tab
        except StaleElementReferenceException:
            continue

    visible_tabs = []
    for tab in driver.find_elements(*MyTeamsPage.TEAM_DETAIL_TABS):
        try:
            if not tab.is_displayed() or not tab.is_enabled():
                continue
            description = (
                tab.get_attribute("content-desc")
                or tab.get_attribute("contentDescription")
                or ""
            )
            bounds = tab.rect
            if bounds["width"] > 0 and bounds["height"] > 0:
                visible_tabs.append(
                    (
                        bounds["y"],
                        bounds["x"],
                        bounds["width"],
                        bounds["height"],
                        description,
                        tab,
                    )
                )
        except StaleElementReferenceException:
            continue

    if not visible_tabs:
        return False

    leaderboard_matches = [
        tab
        for tab in visible_tabs
        if (
            tab[4]
            and tab[4].splitlines()[0].strip().casefold()
            == Texts.LEADERBOARD.casefold()
        )
    ]
    if leaderboard_matches:
        return min(leaderboard_matches, key=lambda item: (item[0], item[1]))[5]

    visible_tabs.sort(key=lambda item: (item[0], item[1]))
    first_tab = visible_tabs[0]
    first_tab_bottom = first_tab[0] + first_tab[3]
    same_row = []
    for tab in visible_tabs:
        tab_bottom = tab[0] + tab[3]
        vertical_overlap = max(
            0,
            min(first_tab_bottom, tab_bottom)
            - max(first_tab[0], tab[0]),
        )
        if vertical_overlap >= min(first_tab[3], tab[3]) * 0.5:
            same_row.append(tab)

    same_row.sort(key=lambda item: item[1])
    return same_row[2][5] if len(same_row) > 2 else False


def _find_you_member_more_button(driver):
    candidates = []
    for row in driver.find_elements(*MEMBER_IMAGE_ROWS_LOCATOR):
        try:
            if not row.is_displayed():
                continue
            description = (
                row.get_attribute("content-desc")
                or row.get_attribute("contentDescription")
                or ""
            )
            if not any(
                line.strip().casefold() == Texts.YOU
                for line in description.splitlines()
            ):
                continue

            row_buttons = []
            for button_xpath in (
                "./android.widget.Button",
                ANY_DESCENDANT_BUTTON_XPATH,
            ):
                for button in row.find_elements(AppiumBy.XPATH, button_xpath):
                    try:
                        if not button.is_displayed() or not button.is_enabled():
                            continue
                        bounds = button.rect
                        if bounds["width"] > 0 and bounds["height"] > 0:
                            row_buttons.append(
                                (bounds["y"], -bounds["x"], button)
                            )
                    except StaleElementReferenceException:
                        continue
                if row_buttons:
                    break

            if row_buttons:
                target_button = min(row_buttons, key=lambda item: item[:2])[2]
                row_bounds = row.rect
                candidates.append(
                    (row_bounds["y"], row_bounds["x"], description, target_button)
                )
        except StaleElementReferenceException:
            continue

    if candidates:
        _, _, description, button = min(candidates, key=lambda item: item[:2])
        return description, button
    return False


def _tabs_right_of_members(driver):
    visible_tabs = []
    for element in driver.find_elements(*MyTeamsPage.TEAM_DETAIL_TABS):
        try:
            if not element.is_displayed() or not element.is_enabled():
                continue
            description = (
                element.get_attribute("content-desc")
                or element.get_attribute("contentDescription")
                or ""
            )
            bounds = element.rect
            if description and bounds["width"] > 0 and bounds["height"] > 0:
                visible_tabs.append((bounds, description, element))
        except StaleElementReferenceException:
            continue

    if not visible_tabs:
        return False

    members_matches = [
        tab
        for tab in visible_tabs
        if (
            tab[1].splitlines()[0].strip().casefold()
            == Texts.MEMBERS
        )
    ]
    if members_matches:
        members = min(
            members_matches,
            key=lambda tab: (tab[0]["y"], tab[0]["x"]),
        )
    else:
        ordered = sorted(
            visible_tabs,
            key=lambda tab: (tab[0]["y"], tab[0]["x"]),
        )
        first_bounds = ordered[0][0]
        first_bottom = first_bounds["y"] + first_bounds["height"]
        same_row = [
            tab
            for tab in ordered
            if max(
                0,
                min(first_bottom, tab[0]["y"] + tab[0]["height"])
                - max(first_bounds["y"], tab[0]["y"]),
            )
            >= min(first_bounds["height"], tab[0]["height"]) * 0.5
        ]
        same_row.sort(key=lambda tab: tab[0]["x"])
        if len(same_row) < 2:
            return False
        members = same_row[1]

    members_bounds = members[0]
    members_bottom = members_bounds["y"] + members_bounds["height"]
    members_right = members_bounds["x"] + members_bounds["width"]
    right_tabs = []

    for bounds, description, element in visible_tabs:
        if element == members[2]:
            continue
        tab_bottom = bounds["y"] + bounds["height"]
        vertical_overlap = max(
            0,
            min(members_bottom, tab_bottom)
            - max(members_bounds["y"], bounds["y"]),
        )
        if (
            vertical_overlap
            >= min(members_bounds["height"], bounds["height"]) * 0.5
            and bounds["x"] >= members_right
        ):
            right_tabs.append((bounds["x"], description, element))

    return members[1], sorted(right_tabs, key=lambda tab: tab[0])


def _tabs_right_of_leaderboard(driver):
    visible_tabs = []
    for element in driver.find_elements(*MyTeamsPage.TEAM_DETAIL_TABS):
        try:
            if not element.is_displayed() or not element.is_enabled():
                continue
            description = (
                element.get_attribute("content-desc")
                or element.get_attribute("contentDescription")
                or ""
            )
            bounds = element.rect
            if description and bounds["width"] > 0 and bounds["height"] > 0:
                visible_tabs.append((bounds, description, element))
        except StaleElementReferenceException:
            continue

    leaderboard_tabs = [
        tab
        for tab in visible_tabs
        if (
            tab[1].splitlines()[0].strip().casefold()
            == Texts.LEADERBOARD.casefold()
        )
    ]
    if not leaderboard_tabs:
        return False

    leaderboard = min(
        leaderboard_tabs,
        key=lambda tab: (tab[0]["y"], tab[0]["x"]),
    )
    leaderboard_bounds = leaderboard[0]
    leaderboard_bottom = leaderboard_bounds["y"] + leaderboard_bounds["height"]
    leaderboard_right = leaderboard_bounds["x"] + leaderboard_bounds["width"]
    right_tabs = []

    for bounds, description, element in visible_tabs:
        if element == leaderboard[2]:
            continue
        tab_bottom = bounds["y"] + bounds["height"]
        vertical_overlap = max(
            0,
            min(leaderboard_bottom, tab_bottom)
            - max(leaderboard_bounds["y"], bounds["y"]),
        )
        if (
            vertical_overlap
            >= min(leaderboard_bounds["height"], bounds["height"]) * 0.5
            and bounds["x"] >= leaderboard_right
        ):
            right_tabs.append((bounds["x"], description, element))

    return leaderboard[1], sorted(right_tabs, key=lambda tab: tab[0])


TEAM_STATS_LOCATOR = (
    AppiumBy.XPATH,
    '//android.view.View[@content-desc="%s\n%s"]'
    % (Texts.TEAM_STATS, Texts.TEAM_STATS_DETAILS),
)
TEAM_MATCHES_LOCATOR = (
    AppiumBy.XPATH,
    '//android.view.View[@content-desc="%s\n%s"]'
    % (Texts.TEAM_MATCHES, Texts.TEAM_MATCHES_DETAILS),
)
UPCOMING_TAB_LOCATOR = (
    AppiumBy.ACCESSIBILITY_ID,
    Texts.UPCOMING,
)
ADD_PLAYER_BY_PHONE_LOCATOR = (
    AppiumBy.XPATH,
    '//android.view.View[@content-desc="%s\n%s"]'
    % (Texts.ADD_PLAYER_BY_PHONE, Texts.INVITE_BY_PHONE),
)
PLAYER_PHONE_NUMBER = Texts.PLAYER_PHONE_NUMBER
PHONE_INPUT_LOCATOR = (
    AppiumBy.CLASS_NAME,
    "android.widget.EditText",
)
FOUND_PHONE_INPUT_LOCATOR = (
    AppiumBy.XPATH,
    f'//android.view.View[@text="{PLAYER_PHONE_NUMBER}"]',
)
FIND_PLAYER_BUTTON_LOCATOR = (
    AppiumBy.XPATH,
    '//android.widget.Button[@content-desc="%s"]' % Texts.FIND_PLAYER,
)
ADD_TO_TEAM_BUTTON_LOCATOR = (
    AppiumBy.ACCESSIBILITY_ID,
    Texts.ADD_TO_TEAM,
)
FOUND_PLAYER_LOCATOR = (
    AppiumBy.XPATH,
    '//android.view.View[contains(@content-desc, "%s")]' % Texts.FOUND_PLAYER,
)
TEAM_NAME_BUTTON_LOCATOR = (
    AppiumBy.XPATH,
    "//android.view.View[@clickable='true' and contains(@content-desc,'%s')]"
    % Texts.TEAM_NAME,
)
TEAM_NAME_INPUT_LOCATOR = (
    AppiumBy.CLASS_NAME,
    "android.widget.EditText",
)
SAVE_TEAM_NAME_BUTTON_LOCATOR = (
    AppiumBy.ACCESSIBILITY_ID,
    Texts.SAVE_NAME,
)
TEAM_PHOTO_LOCATOR = (
    AppiumBy.XPATH,
    '//android.view.View[@content-desc="%s\n%s"]'
    % (Texts.TEAM_PHOTO, Texts.CHANGE_TEAM_PHOTO),
)
MEMBERS_TAB_LOCATOR = (
    AppiumBy.XPATH,
    "//android.view.View[contains(@content-desc,'%s')]" % Texts.MEMBERS_TAB,
)
CONNECTIONS_TAB_LOCATOR = (
    AppiumBy.XPATH,
    "//*[contains(@content-desc,'%s')]" % Texts.CONNECTIONS,
)
ADD_CONNECTION_BUTTON_LOCATOR = (
    AppiumBy.ACCESSIBILITY_ID,
    Texts.ADD,
)
CONNECT_BUTTONS_LOCATOR = (
    AppiumBy.XPATH,
    '//android.widget.Button[@content-desc="%s"]' % Texts.CONNECT,
)
CONFIRM_CONNECTION_BUTTON_LOCATOR = (
    AppiumBy.ACCESSIBILITY_ID,
    Texts.OK,
)
REQUESTS_TAB_LOCATOR = (
    AppiumBy.ACCESSIBILITY_ID,
    Texts.REQUESTS,
)
REQUEST_REMOVE_BUTTONS_LOCATOR = (
    AppiumBy.XPATH,
    '//android.widget.Button[@content-desc="%s" or @tooltip-text="%s"]'
    % (Texts.REQUEST_REMOVE_TOOLTIP, Texts.REQUEST_REMOVE_TOOLTIP),
)
CONFIRM_REMOVE_REQUEST_LOCATOR = (
    AppiumBy.ACCESSIBILITY_ID,
    Texts.REMOVE,
)


def _click_locator_safely(driver, locator, description, attempts=3):
    for attempt in range(attempts):
        try:
            wait_until(driver, EC.visibility_of_element_located(locator))
            element = wait_until(
                driver,
                EC.element_to_be_clickable(locator),
            )
            element.click()
            return
        except StaleElementReferenceException:
            if attempt == attempts - 1:
                raise
            print(
                Texts.STALE_ELEMENT_RETRY.format(
                    description,
                    attempt + 1,
                    attempts,
                )
            )


def _click_element_safely(driver, finder, description, attempts=3):
    for attempt in range(attempts):
        try:
            element = wait_until(driver, finder)
            wait_until(driver, EC.visibility_of(element))
            wait_until(driver, EC.element_to_be_clickable(element)).click()
            return
        except StaleElementReferenceException:
            if attempt == attempts - 1:
                raise
            print(
                Texts.STALE_ELEMENT_RETRY.format(
                    description,
                    attempt + 1,
                    attempts,
                )
            )


def _same_horizontal_row(bounds_a, bounds_b):
    bottom_a = bounds_a["y"] + bounds_a["height"]
    bottom_b = bounds_b["y"] + bounds_b["height"]
    vertical_overlap = max(
        0,
        min(bottom_a, bottom_b) - max(bounds_a["y"], bounds_b["y"]),
    )
    min_height = min(bounds_a["height"], bounds_b["height"])
    return min_height > 0 and vertical_overlap >= min_height * 0.5


def _proposed_tab_by_position(driver):
    upcoming_elements = [
        element
        for element in driver.find_elements(*UPCOMING_TAB_LOCATOR)
        if _is_visible_and_enabled(element)
    ]
    if not upcoming_elements:
        return False

    try:
        upcoming_bounds = upcoming_elements[0].rect
    except StaleElementReferenceException:
        return False

    right_candidates = []
    upcoming_center_x = upcoming_bounds["x"] + upcoming_bounds["width"] / 2

    for element in driver.find_elements(*CLICKABLE_VIEWS_LOCATOR):
        try:
            if not _is_visible_and_enabled(element):
                continue
            bounds = element.rect
            if bounds["width"] <= 0 or bounds["height"] <= 0:
                continue
            if bounds["height"] > upcoming_bounds["height"] * 1.5:
                continue
            if not _same_horizontal_row(upcoming_bounds, bounds):
                continue

            if bounds["x"] < upcoming_bounds["x"] + upcoming_bounds["width"] * 0.5:
                continue

            center_x = bounds["x"] + bounds["width"] / 2
            if center_x <= upcoming_center_x:
                continue

            right_candidates.append((bounds["x"], element))
        except StaleElementReferenceException:
            continue

    if right_candidates:
        return min(right_candidates, key=lambda item: item[0])[1]
    return False


def _is_visible_and_enabled(element):
    try:
        return element.is_displayed() and element.is_enabled()
    except StaleElementReferenceException:
        return False


def _is_displayed(element):
    try:
        return element.is_displayed()
    except StaleElementReferenceException:
        return False


def _read_team_name(driver, attempts=3):
    for attempt in range(attempts):
        try:
            team_name_field = wait_until(
                driver,
                EC.visibility_of_element_located(TEAM_NAME_INPUT_LOCATOR),
            )
            team_name = team_name_field.get_attribute("text") or ""
            return team_name.strip()
        except StaleElementReferenceException:
            if attempt == attempts - 1:
                raise
            print(
                Texts.TEAM_NAME_FIELD_STALE.format(
                    attempt + 1,
                    attempts,
                )
            )


def _right_side_tabs(driver, members_element):
    try:
        members_bounds = members_element.rect
    except StaleElementReferenceException:
        return False

    tab_candidates = []
    for element in driver.find_elements(*CLICKABLE_VIEWS_LOCATOR):
        try:
            if not _is_visible_and_enabled(element):
                continue
            bounds = element.rect
            if bounds["width"] <= 0 or bounds["height"] <= 0:
                continue
            if not _same_horizontal_row(members_bounds, bounds):
                continue
            if bounds["height"] > members_bounds["height"] * 1.5:
                continue

            members_right_edge = members_bounds["x"] + members_bounds["width"]
            if bounds["x"] < members_right_edge:
                continue

            tab_candidates.append((bounds["x"], element))
        except StaleElementReferenceException:
            continue

    tab_candidates.sort(key=lambda item: item[0])
    return [element for _, element in tab_candidates] or False


def _click_tabs_through_connections(driver):
    for tab_number in range(1, 7):
        def tab_at_position(current_driver):
            members_element = next(
                (
                    element
                    for element in current_driver.find_elements(
                        *MEMBERS_TAB_LOCATOR
                    )
                    if _is_visible_and_enabled(element)
                ),
                False,
            )
            if not members_element:
                return False
            tabs = _right_side_tabs(current_driver, members_element)
            if not tabs or len(tabs) < tab_number:
                return False
            return tabs[tab_number - 1]

        for attempt in range(3):
            try:
                tab = wait_until(driver, tab_at_position)
                tab_description = tab.get_attribute("content-desc") or ""
                previous_page_source = driver.page_source
                if not _is_visible_and_enabled(tab):
                    continue
                tab.click()
                print(Texts.CLICKED_TAB_RIGHT_OF_MEMBERS.format(tab_number))

                time.sleep(1)
                wait_until(
                    driver,
                    lambda current_driver: (
                        current_driver.page_source != previous_page_source
                    ),
                )
                if Texts.CONNECTIONS in tab_description:
                    print(Texts.CONNECTIONS_TAB_STOPPED)
                    return
                break
            except StaleElementReferenceException:
                if attempt == 2:
                    raise
                print(Texts.LOG_TAB_VALUE_BECAME_STALE_RE_IDENTIFYING_VALUE_3.format(tab_number, attempt + 1))
        else:
            continue

    raise TimeoutException(Texts.CONNECTION_TABS_NOT_REACHED)


def _visible_connect_buttons(driver):
    screen_size = driver.get_window_size()
    visible_buttons = []
    for button in driver.find_elements(*CONNECT_BUTTONS_LOCATOR):
        try:
            if not _is_visible_and_enabled(button):
                continue
            bounds = button.rect
            if (
                bounds["width"] <= 0
                or bounds["height"] <= 0
                or bounds["x"] < 0
                or bounds["y"] < 0
                or bounds["x"] + bounds["width"] > screen_size["width"]
                or bounds["y"] + bounds["height"] > screen_size["height"]
            ):
                continue
            description = button.get_attribute("content-desc") or ""
            visible_buttons.append(
                (
                    bounds["y"],
                    0 if description == Texts.REMOVE else 1,
                    bounds["x"],
                    button,
                )
            )
        except StaleElementReferenceException:
            continue

    visible_buttons.sort(key=lambda item: (item[0], item[1], item[2]))
    return [button for _, _, _, button in visible_buttons] or False


def _connect_action_completed(button):
    try:
        return (
            not button.is_displayed()
            or not button.is_enabled()
            or button.get_attribute("content-desc") != Texts.CONNECT
        )
    except StaleElementReferenceException:
        return True


def _visible_request_remove_buttons(driver):
    screen_size = driver.get_window_size()
    visible_buttons = []
    for button in driver.find_elements(*REQUEST_REMOVE_BUTTONS_LOCATOR):
        try:
            if not _is_visible_and_enabled(button):
                continue
            bounds = button.rect
            if (
                bounds["width"] <= 0
                or bounds["height"] <= 0
                or bounds["x"] < 0
                or bounds["y"] < 0
                or bounds["x"] + bounds["width"] > screen_size["width"]
                or bounds["y"] + bounds["height"] > screen_size["height"]
            ):
                continue
            visible_buttons.append((bounds["y"], bounds["x"], button))
        except StaleElementReferenceException:
            continue

    visible_buttons.sort(key=lambda item: (item[0], item[1]))
    return [button for _, _, button in visible_buttons] or False


def _click_first_visible_request_remove(driver, attempts=3):
    for attempt in range(attempts):
        try:
            remove_button = wait_until(
                driver,
                lambda current_driver: next(
                    iter(_visible_request_remove_buttons(current_driver)),
                    False,
                ),
            )
            if not _is_visible_and_enabled(remove_button):
                continue
            if (
                remove_button.get_attribute("content-desc") or ""
            ) == Texts.REMOVE:
                remove_button.click()
            else:
                bounds = remove_button.rect
                driver.execute_script(
                    "mobile: clickGesture",
                    {
                        "x": round(bounds["x"] + bounds["width"] * 0.885),
                        "y": round(bounds["y"] + bounds["height"] / 2),
                    },
                )
            return
        except StaleElementReferenceException:
            if attempt == attempts - 1:
                raise
            print(Texts.LOG_FIRST_REQUEST_REMOVE_BUTTON_BECAME_STALE_RE_IDENTIFYING.format(attempt + 1, attempts))

class TeamMemberPage:
    def __init__(self, driver) -> None:
        self.driver = driver

    def run_workflow(self) -> None:
        try:
            self._run_team_navigation()
            self._run_integrated_edit_workflow()
        except TimeoutException as error:
            print(Texts.WORKFLOW_TIMEOUT.format(error))
            raise
        except WebDriverException as error:
            print(Texts.WORKFLOW_FAILURE.format(error))
            raise

    def _run_team_navigation(self) -> None:
        driver = self.driver
        matches_page = MyMatchesPage(driver)
        my_teams_page = MyTeamsPage(driver)
        print(Texts.LOG_WAITING_FOR_THE_PROFILE_ICON_AT_ITS_STABLE)
        profile_icon = wait_until(
            driver,
            matches_page._profile_control_at_home_position,
        )
        wait_until(driver, EC.visibility_of(profile_icon))

        home_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(profile_icon),
        ).click()
        print(Texts.LOG_CLICKED_THE_PROFILE_ICON)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != home_page_source
            ),
        )
        wait_until(
            driver,
            EC.visibility_of_element_located(MyTeamsPage.MY_TEAMS),
        )
        print(Texts.LOG_PROFILE_DRAWER_IS_OPEN)

        wait_until(
            driver,
            EC.element_to_be_clickable(MyTeamsPage.MY_TEAMS),
        ).click()
        print(Texts.LOG_CLICKED_MY_TEAMS)

        wait_until(
            driver,
            EC.visibility_of_element_located(MyTeamsPage.MY_TEAMS_TAB),
        )
        wait_until(
            driver,
            EC.presence_of_element_located(
                MyTeamsPage.TEAM_LIST_SCROLL_VIEW,
            ),
        )
        print(Texts.LOG_MY_TEAMS_PAGE_IS_FULLY_LOADED)

        wait_until(
            driver,
            EC.visibility_of_element_located(
                MyTeamsPage.TEAM_LIST_SCROLL_VIEW,
            ),
        )
        print(Texts.LOG_SCROLLING_TO_THE_BOTTOM_OF_MY_TEAMS)
        my_teams_page._scroll_team_detail_page("down", Texts.MY_TEAMS_PAGE_CONTEXT)

        wait_until(
            driver,
            EC.visibility_of_element_located(
                MyTeamsPage.TEAM_LIST_SCROLL_VIEW,
            ),
        )
        print(Texts.LOG_RETURNING_TO_THE_TOP_OF_MY_TEAMS)
        my_teams_page._scroll_team_detail_page("up", Texts.MY_TEAMS_PAGE_CONTEXT)

        your_squads = wait_until(
            driver,
            EC.visibility_of_element_located(YOUR_SQUADS_LOCATOR),
        )
        wait_until(driver, EC.element_to_be_clickable(your_squads))
        print(Texts.LOG_FOUND_THE_YOUR_SQUADS_SECTION)

        team_card = wait_until(
            driver,
            _first_team_card_below_your_squads,
        )
        wait_until(driver, EC.visibility_of(team_card))
        wait_until(
            driver,
            EC.element_to_be_clickable(team_card),
        ).click()
        print(Texts.LOG_CLICKED_THE_TEAM_CARD_BELOW_YOUR_SQUADS)

        wait_until(
            driver,
            EC.visibility_of_element_located(
                MyTeamsPage.TEAM_DETAIL_TABS,
            ),
        )
        print(Texts.LOG_TEAM_DETAILS_PAGE_IS_FULLY_LOADED)

        wait_until(
            driver,
            EC.visibility_of_element_located(
                MyTeamsPage.TEAM_DETAIL_TABS,
            ),
        )
        my_teams_page._scroll_team_detail_page(
            "down",
            Texts.TEAM_DETAILS_PAGE_CONTEXT,
        )
        wait_until(
            driver,
            EC.visibility_of_element_located(
                MyTeamsPage.TEAM_DETAIL_TABS,
            ),
        )
        my_teams_page._scroll_team_detail_page(
            "up",
            Texts.TEAM_DETAILS_PAGE_CONTEXT,
        )

        members_tab = wait_until(
            driver,
            _second_team_tab_in_display_order,
        )
        wait_until(driver, EC.visibility_of(members_tab))
        tab_description = (
            members_tab.get_attribute("content-desc")
            or members_tab.get_attribute("contentDescription")
            or ""
        )
        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(members_tab),
        ).click()
        print(Texts.LOG_CLICKED_THE_SECOND_TEAM_DETAILS_TAB_BY_POSITION)
        wait_until(
            driver,
            lambda current_driver: my_teams_page._team_tab_loaded(
                current_driver,
                tab_description,
                previous_page_source,
            ),
        )
        print(Texts.LOG_MEMBERS_PAGE_CONTENT_IS_FULLY_LOADED)

        wait_until(
            driver,
            EC.visibility_of_element_located(
                MyTeamsPage.TEAM_DETAIL_TABS,
            ),
        )
        my_teams_page._scroll_team_detail_page("down", Texts.MEMBERS_TAB)
        wait_until(
            driver,
            EC.visibility_of_element_located(
                MyTeamsPage.TEAM_DETAIL_TABS,
            ),
        )
        my_teams_page._scroll_team_detail_page("up", Texts.MEMBERS_TAB)
        print(Texts.LOG_FINISHED_SCROLLING_THE_MEMBERS_PAGE_DOWN_AND_BACK)

        admin_image = wait_until(
            driver,
            _first_admin_image_below_tabs,
        )
        wait_until(driver, EC.visibility_of(admin_image))
        wait_until(
            driver,
            EC.element_to_be_clickable(admin_image),
        ).click()
        print(Texts.LOG_CLICKED_THE_FIRST_ADMIN_IMAGE_BELOW_THE_MEMBERS)

        view_stats = wait_until(
            driver,
            EC.visibility_of_element_located(VIEW_STATS_LOCATOR),
        )
        wait_until(
            driver,
            EC.element_to_be_clickable(view_stats),
        ).click()
        print(Texts.LOG_OPENED_FULL_STATS_FOR_ADMIN)

        stats_page_source = driver.page_source
        driver.back()
        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != stats_page_source
            ),
        )
        print(Texts.LOG_PRESSED_ANDROID_BACK_ONCE_THE_SCREEN_UPDATED)

        first_back_page_source = driver.page_source
        driver.back()
        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != first_back_page_source
            ),
        )
        print(Texts.LOG_PRESSED_ANDROID_BACK_A_SECOND_TIME_THE_SCREEN)

        leaderboard_tab = wait_until(
            driver,
            EC.element_to_be_clickable(LEADERBOARD_TAB_LOCATOR),
        )
        leaderboard_description = (
            leaderboard_tab.get_attribute("content-desc")
            or leaderboard_tab.get_attribute("contentDescription")
            or ""
        )
        previous_page_source = driver.page_source
        leaderboard_tab.click()
        wait_until(
            driver,
            lambda current_driver: my_teams_page._team_tab_loaded(
                current_driver,
                leaderboard_description,
                previous_page_source,
            ),
        )
        print(Texts.LOG_LEADERBOARD_TAB_LOADED)
        my_teams_page._scroll_team_detail_page("down", Texts.LEADERBOARD)
        my_teams_page._scroll_team_detail_page("up", Texts.LEADERBOARD)
        print(Texts.LOG_FINISHED_SCROLLING_THE_LEADERBOARD_TAB_DOWN_AND_BACK)

        right_tab_index = 0
        while True:
            leaderboard_and_right_tabs = wait_until(
                driver,
                _tabs_right_of_leaderboard,
            )
            _, right_tabs = leaderboard_and_right_tabs
            if right_tab_index >= len(right_tabs):
                break

            tab_x, tab_description, tab = right_tabs[right_tab_index]
            tab_name = (
                tab_description.splitlines()[0].strip()
                or Texts.RIGHT_HAND_TAB_AT_X.format(tab_x)
            )
            print(Texts.LOG_OPENING_VALUE_TAB_TO_THE_RIGHT_OF_LEADERBOARD.format(tab_name))
            previous_page_source = driver.page_source
            wait_until(
                driver,
                EC.element_to_be_clickable(tab),
            ).click()
            wait_until(
                driver,
                lambda current_driver: my_teams_page._team_tab_loaded(
                    current_driver,
                    tab_description,
                    previous_page_source,
                ),
            )
            print(Texts.LOG_VALUE_TAB_LOADED.format(tab_name))
            my_teams_page._scroll_team_detail_page("down", tab_name)
            my_teams_page._scroll_team_detail_page("up", tab_name)
            print(Texts.LOG_FINISHED_SCROLLING_THE_VALUE_TAB_DOWN_AND_BACK.format(tab_name))
            right_tab_index += 1

        print(Texts.LOG_PROCESSED_EVERY_TAB_TO_THE_RIGHT_OF_LEADERBOARD)
        final_tab_page_source = driver.page_source
        driver.back()
        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != final_tab_page_source
            ),
        )
        print(Texts.LOG_PRESSED_ANDROID_BACK_ONCE_THE_SCREEN_UPDATED)

        print(Texts.LOG_WAITING_FOR_THE_ADMIN_TAB_TO_BE_VISIBLE)
        wait_until(
            driver,
            EC.visibility_of_element_located(ADMIN_TAB_LOCATOR),
        )
        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(ADMIN_TAB_LOCATOR),
        ).click()
        print(Texts.LOG_CLICKED_THE_ADMIN_TAB)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        wait_until(
            driver,
            EC.visibility_of_element_located(
                MyTeamsPage.TEAM_LIST_SCROLL_VIEW,
            ),
        )
        print(Texts.LOG_ADMIN_PAGE_IS_FULLY_LOADED)

        print(Texts.LOG_SCROLLING_DOWN_TO_THE_BOTTOM_OF_THE_ADMIN)
        my_teams_page._scroll_team_detail_page("down", Texts.ADMIN)
        print(Texts.LOG_REACHED_THE_BOTTOM_OF_THE_ADMIN_PAGE)

        wait_until(
            driver,
            EC.visibility_of_element_located(
                MyTeamsPage.TEAM_LIST_SCROLL_VIEW,
            ),
        )
        print(Texts.LOG_SCROLLING_BACK_UP_TO_THE_TOP_OF_THE)
        my_teams_page._scroll_team_detail_page("up", Texts.ADMIN)
        print(Texts.LOG_REACHED_THE_TOP_OF_THE_ADMIN_PAGE)

        print(Texts.LOG_WAITING_FOR_THE_FIRST_VISIBLE_TEAM_CONTAINER_ON)
        admin_team_card = wait_until(
            driver,
            _first_admin_team_container,
        )
        wait_until(driver, EC.visibility_of(admin_team_card))
        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(admin_team_card),
        ).click()
        print(Texts.LOG_CLICKED_THE_FIRST_VISIBLE_TEAM_CONTAINER_ON_THE)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_ADMIN_TEAM_CONTAINER_SCREEN_UPDATED_AFTER_CLICK)

        wait_until(
            driver,
            EC.visibility_of_element_located(MyTeamsPage.TEAM_DETAIL_TABS),
        )
        print(Texts.LOG_ADMIN_TEAM_DETAILS_PAGE_IS_LOADED)

        print(Texts.LOG_SCROLLING_DOWN_TO_THE_BOTTOM_OF_THE_ADMIN_2)
        my_teams_page._scroll_team_detail_page(
            "down",
            Texts.ADMIN_TEAM_DETAILS_PAGE_CONTEXT,
        )
        wait_until(
            driver,
            EC.visibility_of_element_located(MyTeamsPage.TEAM_DETAIL_TABS),
        )
        print(Texts.LOG_SCROLLING_BACK_UP_TO_THE_TOP_OF_THE_2)
        my_teams_page._scroll_team_detail_page(
            "up",
            Texts.ADMIN_TEAM_DETAILS_PAGE_CONTEXT,
        )
        print(Texts.LOG_RETURNED_TO_THE_TOP_OF_THE_ADMIN_TEAM)

        admin_members_tab = wait_until(
            driver,
            _second_team_tab_in_display_order,
        )
        wait_until(driver, EC.visibility_of(admin_members_tab))
        admin_members_description = (
            admin_members_tab.get_attribute("content-desc")
            or admin_members_tab.get_attribute("contentDescription")
            or ""
        )
        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(admin_members_tab),
        ).click()
        print(Texts.LOG_CLICKED_THE_SECOND_TEAM_DETAILS_TAB_BY_POSITION)

        wait_until(
            driver,
            lambda current_driver: my_teams_page._team_tab_loaded(
                current_driver,
                admin_members_description,
                previous_page_source,
            ),
        )
        wait_until(
            driver,
            EC.visibility_of_element_located(MyTeamsPage.TEAM_DETAIL_TABS),
        )
        print(Texts.LOG_ADMIN_MEMBERS_PAGE_IS_FULLY_LOADED)

        window_size = driver.get_window_size()
        scroll_down_gesture = {
            "left": int(window_size["width"] * 0.05),
            "top": int(window_size["height"] * 0.25),
            "width": int(window_size["width"] * 0.90),
            "height": int(window_size["height"] * 0.65),
            "direction": "down",
            "percent": 0.8,
        }
        print(Texts.LOG_PERFORMING_5_DOWNWARD_SCROLLS_ON_THE_ADMIN_MEMBERS)
        for scroll_number in range(1, 6):
            can_scroll_more = driver.execute_script(
                "mobile: scrollGesture",
                scroll_down_gesture,
            )
            print(Texts.LOG_COMPLETED_ADMIN_MEMBERS_DOWNWARD_SCROLL_VALUE_5_CAN.format(scroll_number, can_scroll_more))

        wait_until(
            driver,
            EC.visibility_of_element_located(MyTeamsPage.TEAM_DETAIL_TABS),
        )
        print(Texts.LOG_SCROLLING_BACK_UP_TO_THE_TOP_OF_THE_3)
        my_teams_page._scroll_team_detail_page("up", Texts.ADMIN_MEMBERS_PAGE_CONTEXT)
        print(Texts.LOG_RETURNED_TO_THE_TOP_OF_THE_ADMIN_MEMBERS)

        print(Texts.LOG_WAITING_FOR_THE_THREE_DOTS_BUTTON_UNDER_THE)
        player_more_button = wait_until(
            driver,
            _first_player_more_button,
        )
        wait_until(driver, EC.visibility_of(player_more_button))
        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(player_more_button),
        ).click()
        print(Texts.LOG_CLICKED_THE_THREE_DOTS_BUTTON_UNDER_THE_PLAYERS)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_PLAYER_OPTIONS_SCREEN_UPDATED_AFTER_CLICKING_THREE_DOTS)

        print(Texts.LOG_WAITING_FOR_THE_VIEW_STATS_BUTTON_TO_BE)
        wait_until(
            driver,
            EC.visibility_of_element_located(VIEW_STATS_BUTTON_LOCATOR),
        )
        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(VIEW_STATS_BUTTON_LOCATOR),
        ).click()
        print(Texts.LOG_CLICKED_VIEW_STATS)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        wait_until(
            driver,
            EC.invisibility_of_element_located(VIEW_STATS_BUTTON_LOCATOR),
        )
        print(Texts.LOG_PLAYER_STATS_PAGE_IS_LOADED)

        stats_page_source = driver.page_source
        driver.back()
        print(Texts.LOG_PRESSED_ANDROID_BACK_ONCE_FROM_THE_PLAYER_STATS)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != stats_page_source
            ),
        )
        wait_until(
            driver,
            EC.visibility_of_element_located(MyTeamsPage.TEAM_DETAIL_TABS),
        )
        wait_until(
            driver,
            EC.visibility_of_element_located(PLAYERS_SECTION_LOCATOR),
        )
        print(Texts.LOG_ADMIN_MEMBERS_PAGE_IS_LOADED_AGAIN)

        print(Texts.LOG_WAITING_FOR_THE_THREE_DOTS_BUTTON_UNDER_THE)
        player_more_button = wait_until(
            driver,
            _first_player_more_button,
        )
        wait_until(driver, EC.visibility_of(player_more_button))
        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(player_more_button),
        ).click()
        print(Texts.LOG_CLICKED_THE_THREE_DOTS_BUTTON_UNDER_THE_PLAYERS_2)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_PLAYER_OPTIONS_SCREEN_UPDATED_AFTER_CLICKING_THREE_DOTS)

        print(Texts.LOG_WAITING_FOR_THE_MAKE_ADMIN_OPTION_TO_BE)
        wait_until(
            driver,
            EC.visibility_of_element_located(MAKE_ADMIN_LOCATOR),
        )
        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(MAKE_ADMIN_LOCATOR),
        ).click()
        print(Texts.LOG_CLICKED_MAKE_ADMIN)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_SCREEN_UPDATED_AFTER_CLICKING_MAKE_ADMIN)

        wait_until(
            driver,
            EC.visibility_of_element_located(MyTeamsPage.TEAM_DETAIL_TABS),
        )
        wait_until(
            driver,
            EC.visibility_of_element_located(PLAYERS_SECTION_LOCATOR),
        )
        print(Texts.LOG_WAITING_FOR_THE_THREE_DOTS_BUTTON_UNDER_THE)
        player_more_button = wait_until(
            driver,
            _first_player_more_button,
        )
        wait_until(driver, EC.visibility_of(player_more_button))
        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(player_more_button),
        ).click()
        print(Texts.LOG_CLICKED_THE_THREE_DOTS_BUTTON_UNDER_THE_PLAYERS)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_PLAYER_OPTIONS_SCREEN_UPDATED)

        print(Texts.LOG_WAITING_FOR_THE_REMOVE_FROM_TEAM_OPTION_TO)
        wait_until(
            driver,
            EC.visibility_of_element_located(REMOVE_FROM_TEAM_LOCATOR),
        )
        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(REMOVE_FROM_TEAM_LOCATOR),
        ).click()
        print(Texts.LOG_CLICKED_REMOVE_FROM_TEAM)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        wait_until(
            driver,
            EC.visibility_of_element_located(REMOVE_CONFIRM_LOCATOR),
        )
        print(Texts.LOG_REMOVE_CONFIRMATION_POPUP_IS_VISIBLE)

        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(REMOVE_CONFIRM_LOCATOR),
        ).click()
        print(Texts.LOG_CLICKED_REMOVE_TO_CONFIRM)

        wait_until(
            driver,
            EC.invisibility_of_element_located(REMOVE_CONFIRM_LOCATOR),
        )
        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_PLAYER_REMOVAL_COMPLETED)

        print(Texts.LOG_WAITING_FOR_THE_LEADERBOARD_TAB)
        admin_leaderboard_tab = wait_until(
            driver,
            _leaderboard_tab,
        )
        wait_until(driver, EC.visibility_of(admin_leaderboard_tab))
        admin_leaderboard_description = (
            admin_leaderboard_tab.get_attribute("content-desc")
            or admin_leaderboard_tab.get_attribute("contentDescription")
            or ""
        )
        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(admin_leaderboard_tab),
        ).click()
        print(Texts.LOG_CLICKED_THE_LEADERBOARD_TAB)

        wait_until(
            driver,
            lambda current_driver: my_teams_page._team_tab_loaded(
                current_driver,
                admin_leaderboard_description,
                previous_page_source,
            ),
        )
        wait_until(
            driver,
            EC.visibility_of_element_located(MyTeamsPage.TEAM_DETAIL_TABS),
        )
        print(Texts.LOG_ADMIN_LEADERBOARD_PAGE_IS_LOADED)

        print(Texts.LOG_SCROLLING_DOWN_TO_THE_BOTTOM_OF_THE_ADMIN_3)
        my_teams_page._scroll_team_detail_page("down", Texts.ADMIN_LEADERBOARD_PAGE_CONTEXT)
        print(Texts.LOG_REACHED_THE_BOTTOM_OF_THE_ADMIN_LEADERBOARD_PAGE)

        print(Texts.LOG_SCROLLING_BACK_UP_TO_THE_TOP_OF_THE_4)
        my_teams_page._scroll_team_detail_page("up", Texts.ADMIN_LEADERBOARD_PAGE_CONTEXT)
        print(Texts.LOG_RETURNED_TO_THE_TOP_OF_THE_ADMIN_LEADERBOARD)

        print(Texts.LOG_PROCESSING_ALL_TABS_POSITIONED_TO_THE_RIGHT_OF)
        visited_right_tabs = set()
        while True:
            _, right_tabs = wait_until(
                driver,
                _tabs_right_of_leaderboard,
            )
            next_tab = next(
                (
                    item
                    for item in right_tabs
                    if item[1] not in visited_right_tabs
                ),
                None,
            )
            if next_tab is None:
                break

            tab_x, tab_description, tab = next_tab
            tab_name = (
                tab_description.splitlines()[0].strip()
                or Texts.RIGHT_HAND_TAB_AT_X.format(tab_x)
            )
            visited_right_tabs.add(tab_description)
            print(Texts.LOG_OPENING_VALUE_TAB_TO_THE_RIGHT_OF_LEADERBOARD.format(tab_name))
            previous_page_source = driver.page_source
            wait_until(driver, EC.visibility_of(tab))
            wait_until(
                driver,
                EC.element_to_be_clickable(tab),
            ).click()

            wait_until(
                driver,
                lambda current_driver: my_teams_page._team_tab_loaded(
                    current_driver,
                    tab_description,
                    previous_page_source,
                ),
            )
            wait_until(
                driver,
                EC.visibility_of_element_located(MyTeamsPage.TEAM_DETAIL_TABS),
            )
            print(Texts.LOG_ADMIN_VALUE_TAB_IS_LOADED.format(tab_name))

            print(Texts.LOG_SCROLLING_DOWN_TO_THE_BOTTOM_OF_THE_ADMIN_4.format(tab_name))
            my_teams_page._scroll_team_detail_page("down", Texts.ADMIN_TAB_CONTEXT.format(tab_name))
            print(Texts.LOG_REACHED_THE_BOTTOM_OF_THE_ADMIN_VALUE_TAB.format(tab_name))

            print(Texts.LOG_SCROLLING_BACK_UP_TO_THE_TOP_OF_THE_8.format(tab_name))
            my_teams_page._scroll_team_detail_page("up", Texts.ADMIN_TAB_CONTEXT.format(tab_name))
            print(Texts.LOG_RETURNED_TO_THE_TOP_OF_THE_ADMIN_VALUE.format(tab_name))

        print(Texts.LOG_PROCESSED_EVERY_TAB_TO_THE_RIGHT_OF_LEADERBOARD_2)

        previous_page_source = driver.page_source
        driver.back()
        print(Texts.LOG_PRESSED_ANDROID_BACK_ONCE_FROM_THE_ADMIN_TEAM)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_SCREEN_UPDATED_AFTER_PRESSING_ANDROID_BACK)

        print(Texts.LOG_WAITING_FOR_THE_MEMBER_TAB_TO_BE_VISIBLE)
        wait_until(
            driver,
            EC.visibility_of_element_located(MEMBER_TAB_LOCATOR),
        )
        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(MEMBER_TAB_LOCATOR),
        ).click()
        print(Texts.LOG_CLICKED_THE_MEMBER_TAB)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        wait_until(
            driver,
            EC.visibility_of_element_located(
                MyTeamsPage.TEAM_LIST_SCROLL_VIEW,
            ),
        )
        print(Texts.LOG_MEMBERS_MEMBER_PAGE_IS_FULLY_LOADED)

        print(Texts.LOG_SCROLLING_DOWN_TO_THE_BOTTOM_OF_THE_MEMBER)
        my_teams_page._scroll_team_detail_page("down", Texts.MEMBER)
        print(Texts.LOG_REACHED_THE_BOTTOM_OF_THE_MEMBER_PAGE)

        wait_until(
            driver,
            EC.visibility_of_element_located(
                MyTeamsPage.TEAM_LIST_SCROLL_VIEW,
            ),
        )
        print(Texts.LOG_SCROLLING_BACK_UP_TO_THE_TOP_OF_THE_5)
        my_teams_page._scroll_team_detail_page("up", Texts.MEMBER)
        print(Texts.LOG_REACHED_THE_TOP_OF_THE_MEMBER_PAGE)

        print(Texts.LOG_WAITING_FOR_THE_FIRST_VISIBLE_TEAM_CONTAINER_ON_2)
        member_team_card = wait_until(
            driver,
            _first_member_team_container,
        )
        wait_until(driver, EC.visibility_of(member_team_card))
        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(member_team_card),
        ).click()
        print(Texts.LOG_CLICKED_THE_FIRST_VISIBLE_TEAM_CONTAINER_ON_THE_2)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_MEMBER_TEAM_CONTAINER_SCREEN_UPDATED_AFTER_CLICK)

        wait_until(
            driver,
            EC.visibility_of_element_located(MyTeamsPage.TEAM_DETAIL_TABS),
        )
        print(Texts.LOG_MEMBER_TEAM_DETAILS_PAGE_IS_LOADED)

        print(Texts.LOG_SCROLLING_DOWN_TO_THE_BOTTOM_OF_THE_MEMBER_2)
        my_teams_page._scroll_team_detail_page(
            "down",
            Texts.MEMBER_TEAM_DETAILS_PAGE_CONTEXT,
        )
        wait_until(
            driver,
            EC.visibility_of_element_located(MyTeamsPage.TEAM_DETAIL_TABS),
        )
        print(Texts.LOG_SCROLLING_BACK_UP_TO_THE_TOP_OF_THE_6)
        my_teams_page._scroll_team_detail_page(
            "up",
            Texts.MEMBER_TEAM_DETAILS_PAGE_CONTEXT,
        )
        print(Texts.LOG_RETURNED_TO_THE_TOP_OF_THE_MEMBER_TEAM)

        member_members_tab = wait_until(
            driver,
            _second_team_tab_in_display_order,
        )
        wait_until(driver, EC.visibility_of(member_members_tab))
        member_members_description = (
            member_members_tab.get_attribute("content-desc")
            or member_members_tab.get_attribute("contentDescription")
            or ""
        )
        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(member_members_tab),
        ).click()
        print(Texts.LOG_CLICKED_THE_SECOND_TEAM_DETAILS_TAB_BY_POSITION)

        wait_until(
            driver,
            lambda current_driver: my_teams_page._team_tab_loaded(
                current_driver,
                member_members_description,
                previous_page_source,
            ),
        )
        wait_until(
            driver,
            EC.visibility_of_element_located(MyTeamsPage.TEAM_DETAIL_TABS),
        )
        print(Texts.LOG_MEMBER_MEMBERS_PAGE_IS_FULLY_LOADED)

        print(Texts.LOG_SCROLLING_DOWN_TO_THE_BOTTOM_OF_THE_MEMBER_3)
        my_teams_page._scroll_team_detail_page("down", Texts.MEMBER_MEMBERS_PAGE_CONTEXT)
        wait_until(
            driver,
            EC.visibility_of_element_located(MyTeamsPage.TEAM_DETAIL_TABS),
        )
        print(Texts.LOG_SCROLLING_BACK_UP_TO_THE_TOP_OF_THE_7)
        my_teams_page._scroll_team_detail_page("up", Texts.MEMBER_MEMBERS_PAGE_CONTEXT)
        print(Texts.LOG_RETURNED_TO_THE_TOP_OF_THE_MEMBER_MEMBERS)

        print(Texts.LOG_CHECKING_THE_MEMBERS_LIST_FOR_A_USER_MARKED)
        you_member_match = _find_you_member_more_button(driver)
        if not you_member_match:
            scroll_window_size = driver.get_window_size()
            member_search_gesture = {
                "left": int(scroll_window_size["width"] * 0.05),
                "top": int(scroll_window_size["height"] * 0.25),
                "width": int(scroll_window_size["width"] * 0.90),
                "height": int(scroll_window_size["height"] * 0.65),
                "direction": "down",
                "percent": 0.8,
            }
            for _ in range(40):
                can_scroll_more = driver.execute_script(
                    "mobile: scrollGesture",
                    member_search_gesture,
                )
                you_member_match = _find_you_member_more_button(driver)
                if you_member_match or not can_scroll_more:
                    break

        if you_member_match:
            you_description, you_more_button = you_member_match
            you_display_name = you_description.splitlines()[0].strip()
            print(Texts.LOG_DETECTED_USER_MARKED_YOU_VALUE_CLICKING_THEIR_THREE.format(you_display_name))
            wait_until(driver, EC.visibility_of(you_more_button))
            previous_page_source = driver.page_source
            wait_until(
                driver,
                EC.element_to_be_clickable(you_more_button),
            ).click()
            print(Texts.LOG_CLICKED_THE_THREE_DOTS_BUTTON_FOR_VALUE_MARKED.format(you_display_name))

            wait_until(
                driver,
                lambda current_driver: (
                    current_driver.page_source != previous_page_source
                ),
            )
            print(Texts.LOG_WAITING_FOR_THE_LEAVE_TEAM_OPTION_TO_BE)
            wait_until(
                driver,
                EC.visibility_of_element_located(LEAVE_TEAM_LOCATOR),
            )
            previous_page_source = driver.page_source
            wait_until(
                driver,
                EC.element_to_be_clickable(LEAVE_TEAM_LOCATOR),
            ).click()
            print(Texts.LOG_CLICKED_LEAVE_TEAM)

            wait_until(
                driver,
                lambda current_driver: (
                    current_driver.page_source != previous_page_source
                ),
            )
            wait_until(
                driver,
                EC.visibility_of_element_located(LEAVE_CONFIRM_LOCATOR),
            )
            print(Texts.LOG_LEAVE_CONFIRMATION_POPUP_IS_VISIBLE)

            previous_page_source = driver.page_source
            wait_until(
                driver,
                EC.element_to_be_clickable(LEAVE_CONFIRM_LOCATOR),
            ).click()
            print(Texts.LOG_CLICKED_LEAVE_TO_CONFIRM_LEAVING_THE_TEAM)

            wait_until(
                driver,
                EC.invisibility_of_element_located(LEAVE_CONFIRM_LOCATOR),
            )
            wait_until(
                driver,
                lambda current_driver: (
                    current_driver.page_source != previous_page_source
                ),
            )
            print(Texts.LOG_LEAVE_TEAM_ACTION_COMPLETED)
        else:
            print(Texts.LOG_NO_USER_WITH_THE_YOU_LABEL_WAS_FOUND)
            my_teams_page._scroll_team_detail_page("up", Texts.MEMBER_MEMBERS_PAGE_CONTEXT)
            visited_member_right_tabs = set()
            while True:
                _, right_tabs = wait_until(
                    driver,
                    _tabs_right_of_members,
                )
                next_tab = next(
                    (
                        item
                        for item in right_tabs
                        if item[1] not in visited_member_right_tabs
                    ),
                    None,
                )
                if next_tab is None:
                    break

                tab_x, tab_description, tab = next_tab
                tab_name = (
                    tab_description.splitlines()[0].strip()
                    or Texts.RIGHT_HAND_TAB_AT_X.format(tab_x)
                )
                visited_member_right_tabs.add(tab_description)
                print(Texts.LOG_OPENING_VALUE_TAB_TO_THE_RIGHT_OF_MEMBERS.format(tab_name))
                previous_page_source = driver.page_source
                wait_until(driver, EC.visibility_of(tab))
                wait_until(
                    driver,
                    EC.element_to_be_clickable(tab),
                ).click()

                wait_until(
                    driver,
                    lambda current_driver: my_teams_page._team_tab_loaded(
                        current_driver,
                        tab_description,
                        previous_page_source,
                    ),
                )
                wait_until(
                    driver,
                    EC.visibility_of_element_located(
                        MyTeamsPage.TEAM_DETAIL_TABS,
                    ),
                )
                print(Texts.LOG_MEMBER_VALUE_TAB_IS_LOADED.format(tab_name))

                print(Texts.LOG_SCROLLING_DOWN_TO_THE_BOTTOM_OF_THE_MEMBER_4.format(tab_name))
                my_teams_page._scroll_team_detail_page(
                    "down",
                    Texts.MEMBER_TAB_CONTEXT.format(tab_name),
                )
                print(Texts.LOG_REACHED_THE_BOTTOM_OF_THE_MEMBER_VALUE_TAB.format(tab_name))

                print(Texts.LOG_SCROLLING_BACK_UP_TO_THE_TOP_OF_THE_9.format(tab_name))
                my_teams_page._scroll_team_detail_page(
                    "up",
                    Texts.MEMBER_TAB_CONTEXT.format(tab_name),
                )
                print(Texts.LOG_RETURNED_TO_THE_TOP_OF_THE_MEMBER_VALUE.format(tab_name))

            print(Texts.LOG_PROCESSED_EVERY_TAB_TO_THE_RIGHT_OF_MEMBERS)

        print(Texts.LOG_WAITING_FOR_THE_ALL_TAB_TO_BE_VISIBLE)
        wait_until(
            driver,
            EC.visibility_of_element_located(ALL_TAB_LOCATOR),
        )
        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(ALL_TAB_LOCATOR),
        ).click()
        print(Texts.LOG_CLICKED_THE_ALL_TAB)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        wait_until(
            driver,
            EC.visibility_of_element_located(
                MyTeamsPage.TEAM_LIST_SCROLL_VIEW,
            ),
        )
        print(Texts.LOG_ALL_TEAMS_PAGE_IS_FULLY_LOADED)

        print(Texts.LOG_WAITING_FOR_THE_FIRST_VISIBLE_TEAM_CONTAINER_ON_3)
        all_team_card = wait_until(
            driver,
            _first_all_team_container,
        )
        wait_until(driver, EC.visibility_of(all_team_card))
        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(all_team_card),
        ).click()
        print(Texts.LOG_CLICKED_THE_FIRST_VISIBLE_TEAM_CONTAINER_ON_THE_3)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_ALL_TEAMS_CONTAINER_SCREEN_UPDATED_AFTER_CLICK)

        previous_page_source = driver.page_source
        driver.back()
        print(Texts.LOG_PRESSED_ANDROID_BACK_ONCE_FROM_THE_ALL_TEAMS)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        wait_until(
            driver,
            EC.visibility_of_element_located(ADMIN_TAB_LOCATOR),
        )
        print(Texts.LOG_RETURNED_TO_THE_MY_TEAMS_SCREEN_ADMIN_TAB)

        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(ADMIN_TAB_LOCATOR),
        ).click()
        print(Texts.LOG_CLICKED_THE_ADMIN_TAB)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        wait_until(
            driver,
            EC.visibility_of_element_located(
                MyTeamsPage.TEAM_LIST_SCROLL_VIEW,
            ),
        )
        print(Texts.LOG_ADMIN_PAGE_IS_FULLY_LOADED)

        print(Texts.LOG_WAITING_FOR_THE_FIRST_VISIBLE_TEAM_CONTAINER_ON)
        previous_page_source = driver.page_source
        for attempt in range(3):
            try:
                edit_admin_team_card = wait_until(
                    driver,
                    _first_admin_team_container,
                )
                wait_until(driver, EC.visibility_of(edit_admin_team_card))
                wait_until(
                    driver,
                    EC.element_to_be_clickable(edit_admin_team_card),
                ).click()
                break
            except StaleElementReferenceException:
                if attempt == 2:
                    raise
                print(Texts.LOG_FIRST_ADMIN_TEAM_CONTAINER_BECAME_STALE_RETRYING_VALUE.format(attempt + 1))
        print(Texts.LOG_CLICKED_THE_FIRST_VISIBLE_TEAM_CONTAINER_ON_THE)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        wait_until(
            driver,
            EC.visibility_of_element_located(MyTeamsPage.TEAM_DETAIL_TABS),
        )
        print(Texts.LOG_SELECTED_ADMIN_TEAM_PAGE_IS_FULLY_LOADED)


    def _run_integrated_edit_workflow(self) -> None:
        driver = self.driver
        print(Texts.LOG_WAITING_FOR_THE_EDIT_TEAM_ICON_TO_BE)
        wait_until(
            driver,
            EC.visibility_of_element_located(MyTeamsPage.EDIT_TEAM_ICON),
        )
        previous_page_source = driver.page_source
        wait_until(
            driver,
            EC.element_to_be_clickable(MyTeamsPage.EDIT_TEAM_ICON),
        ).click()
        print(Texts.LOG_CLICKED_THE_EDIT_TEAM_ICON)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_EDIT_TEAM_SCREEN_UPDATED_AFTER_CLICK)

        wait_until(
            driver,
            EC.visibility_of_element_located(TEAM_STATS_LOCATOR),
        )

        print(Texts.LOG_WAITING_FOR_TEAM_STATS_BUTTON_TO_BE_VISIBLE)
        previous_page_source = driver.page_source
        _click_locator_safely(
            driver,
            TEAM_STATS_LOCATOR,
            Texts.TEAM_STATS_BUTTON_LABEL,
        )
        print(Texts.LOG_CLICKED_TEAM_STATS)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_WAITING_3_SECONDS_ON_THE_TEAM_STATS_SCREEN)
        time.sleep(3)

        print(Texts.LOG_WAITING_FOR_EDIT_TEAM_BUTTON_TO_BE_VISIBLE)
        previous_page_source = driver.page_source
        _click_locator_safely(
            driver,
            MyTeamsPage.EDIT_TEAM_ICON,
            Texts.EDIT_TEAM_BUTTON_LABEL,
        )
        print(Texts.LOG_CLICKED_EDIT_TEAM)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_WAITING_FOR_TEAM_MATCHES_BUTTON_TO_BE_VISIBLE)
        previous_page_source = driver.page_source
        _click_locator_safely(
            driver,
            TEAM_MATCHES_LOCATOR,
            Texts.TEAM_MATCHES_BUTTON_LABEL,
        )
        print(Texts.LOG_CLICKED_TEAM_MATCHES)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_WAITING_5_SECONDS_ON_THE_TEAM_MATCHES_SCREEN)
        time.sleep(5)

        print(Texts.LOG_WAITING_FOR_UPCOMING_TAB_TO_BE_VISIBLE_AND)
        previous_page_source = driver.page_source
        _click_locator_safely(
            driver,
            UPCOMING_TAB_LOCATOR,
            Texts.UPCOMING_TAB_LABEL,
        )
        print(Texts.LOG_CLICKED_UPCOMING_TAB)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_WAITING_FOR_PROPOSED_TAB_BY_POSITION)
        previous_page_source = driver.page_source
        _click_element_safely(
            driver,
            _proposed_tab_by_position,
            Texts.PROPOSED_TAB_LABEL,
        )
        print(Texts.LOG_CLICKED_PROPOSED_TAB_BY_POSITION)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_WAITING_FOR_COMPLETED_TAB_TO_BE_VISIBLE_AND)
        previous_page_source = driver.page_source
        _click_element_safely(
            driver,
            _completed_match_tab_by_position,
            Texts.COMPLETED_TAB_LABEL,
        )
        print(Texts.LOG_CLICKED_COMPLETED_TAB_BY_POSITION)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        matches_page_source = driver.page_source
        driver.back()
        print(Texts.LOG_PRESSED_ANDROID_BACK_ONCE)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != matches_page_source
            ),
        )
        print(Texts.LOG_SCREEN_UPDATED_AFTER_ANDROID_BACK)

        print(Texts.LOG_WAITING_FOR_EDIT_BUTTON_TO_BE_VISIBLE_AND)
        previous_page_source = driver.page_source
        _click_locator_safely(
            driver,
            MyTeamsPage.EDIT_TEAM_ICON,
            Texts.EDIT_BUTTON_LABEL,
        )
        print(Texts.LOG_CLICKED_EDIT_BUTTON)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        wait_until(
            driver,
            EC.visibility_of_element_located(
                ADD_PLAYER_BY_PHONE_LOCATOR
            ),
        )
        print(Texts.LOG_EDIT_SCREEN_IS_LOADED)

        print(Texts.LOG_WAITING_FOR_ADD_PLAYER_BY_PHONE_BUTTON_TO)
        previous_page_source = driver.page_source
        _click_locator_safely(
            driver,
            ADD_PLAYER_BY_PHONE_LOCATOR,
            Texts.ADD_PLAYER_BY_PHONE_BUTTON_LABEL,
        )
        print(Texts.LOG_CLICKED_ADD_PLAYER_BY_PHONE)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_WAITING_FOR_PHONE_NUMBER_INPUT_FIELD_TO_BE)
        for attempt in range(3):
            try:
                phone_field = wait_until(
                    driver,
                    EC.visibility_of_element_located(
                        PHONE_INPUT_LOCATOR
                    ),
                )
                wait_until(
                    driver,
                    EC.element_to_be_clickable(
                        PHONE_INPUT_LOCATOR
                    ),
                )
                phone_field.click()
                phone_field = wait_until(
                    driver,
                    EC.element_to_be_clickable(
                        PHONE_INPUT_LOCATOR
                    ),
                )
                phone_field.clear()
                phone_field.send_keys(PLAYER_PHONE_NUMBER)
                break
            except StaleElementReferenceException:
                if attempt == 2:
                    raise
                print(Texts.LOG_PHONE_INPUT_FIELD_BECAME_STALE_RETRYING_VALUE_3.format(attempt + 1))

        def phone_number_entered(current_driver):
            if (
                PLAYER_PHONE_NUMBER
                in (current_driver.page_source or "")
            ):
                return True
            for locator in (
                PHONE_INPUT_LOCATOR,
                FOUND_PHONE_INPUT_LOCATOR,
            ):
                for element in current_driver.find_elements(*locator):
                    current_value = element.get_attribute("text") or ""
                    digits_only = "".join(
                        character
                        for character in current_value
                        if character.isdigit()
                    )
                    if (
                        PLAYER_PHONE_NUMBER in digits_only
                        or current_value.strip()
                        == PLAYER_PHONE_NUMBER
                    ):
                        return True
            return False

        wait_until(driver, phone_number_entered)
        assert phone_number_entered(driver), (
            Texts.EXPECTED_PHONE_NUMBER.format(
                PLAYER_PHONE_NUMBER
            )
        )
        print(Texts.LOG_VERIFIED_PHONE_NUMBER_ENTERED_VALUE.format(PLAYER_PHONE_NUMBER))

        find_player_elements = driver.find_elements(
            *FIND_PLAYER_BUTTON_LOCATOR
        )
        if find_player_elements:
            print(Texts.LOG_WAITING_FOR_FIND_PLAYER_BUTTON_TO_BE_VISIBLE)
            previous_page_source = driver.page_source
            _click_locator_safely(
                driver,
                FIND_PLAYER_BUTTON_LOCATOR,
                Texts.FIND_PLAYER_BUTTON_LABEL,
            )
            print(Texts.LOG_CLICKED_FIND_PLAYER)

            wait_until(
                driver,
                lambda current_driver: (
                    current_driver.page_source != previous_page_source
                ),
            )
            print(Texts.LOG_WAITING_3_SECONDS_AFTER_CLICKING_FIND_PLAYER)
            time.sleep(3)
        else:
            wait_until(
                driver,
                EC.visibility_of_element_located(
                    FOUND_PLAYER_LOCATOR
                ),
            )
            print(Texts.LOG_PLAYER_WAS_FOUND_AUTOMATICALLY_AFTER_ENTERING_THE_NUMBER)

        print(Texts.LOG_WAITING_FOR_ADD_TO_TEAM_BUTTON_TO_BE)
        previous_page_source = driver.page_source
        _click_locator_safely(
            driver,
            ADD_TO_TEAM_BUTTON_LOCATOR,
            Texts.ADD_TO_TEAM_BUTTON_LABEL,
        )
        print(Texts.LOG_CLICKED_ADD_TO_TEAM)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_SCREEN_UPDATED_AFTER_CLICKING_ADD_TO_TEAM)

        print(Texts.LOG_WAITING_FOR_EDIT_BUTTON_TO_OPEN_TEAM_EDITING)
        previous_page_source = driver.page_source
        _click_locator_safely(
            driver,
            MyTeamsPage.EDIT_TEAM_ICON,
            Texts.EDIT_BUTTON_LABEL,
        )
        print(Texts.LOG_CLICKED_EDIT_BUTTON_FOR_TEAM_NAME_EDITING)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_WAITING_FOR_TEAM_NAME_BUTTON_TO_BE_VISIBLE)
        previous_page_source = driver.page_source
        _click_locator_safely(
            driver,
            TEAM_NAME_BUTTON_LOCATOR,
            Texts.TEAM_NAME_BUTTON_LABEL,
        )
        print(Texts.LOG_CLICKED_TEAM_NAME)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )

        existing_team_name = _read_team_name(driver)
        assert existing_team_name, Texts.TEAM_NAME_EMPTY

        random_number = random.randint(10, 99)
        updated_team_name = f"{existing_team_name.rstrip()} {random_number}"

        print(Texts.LOG_EXISTING_TEAM_NAME_VALUE_GENERATED_NUMBER_VALUE_UPDATED.format(existing_team_name, random_number, updated_team_name))

        for attempt in range(3):
            try:
                team_name_field = wait_until(
                    driver,
                    EC.visibility_of_element_located(
                        TEAM_NAME_INPUT_LOCATOR
                    ),
                )
                team_name_field.click()
                team_name_field = wait_until(
                    driver,
                    EC.element_to_be_clickable(
                        TEAM_NAME_INPUT_LOCATOR
                    ),
                )
                team_name_field.clear()
                team_name_field.send_keys(updated_team_name)
                break
            except StaleElementReferenceException:
                if attempt == 2:
                    raise
                print(Texts.LOG_TEAM_NAME_FIELD_BECAME_STALE_RETRYING_VALUE_3.format(attempt + 1))

        wait_until(
            driver,
            lambda current_driver: any(
                (element.get_attribute("text") or "").strip()
                == updated_team_name
                for element in current_driver.find_elements(
                    *TEAM_NAME_INPUT_LOCATOR
                )
            ),
        )
        print(Texts.LOG_VERIFIED_THE_UPDATED_TEAM_NAME_IN_THE_INPUT)

        previous_page_source = driver.page_source
        _click_locator_safely(
            driver,
            SAVE_TEAM_NAME_BUTTON_LOCATOR,
            Texts.SAVE_NAME_BUTTON_LABEL,
        )
        print(Texts.LOG_CLICKED_SAVE_NAME)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_TEAM_NAME_WAS_SAVED_SUCCESSFULLY)

        print(Texts.LOG_WAITING_FOR_EDIT_BUTTON_TO_OPEN_TEAM_PHOTO)
        previous_page_source = driver.page_source
        _click_locator_safely(
            driver,
            MyTeamsPage.EDIT_TEAM_ICON,
            Texts.EDIT_BUTTON_LABEL,
        )
        print(Texts.LOG_CLICKED_EDIT_BUTTON_FOR_TEAM_PHOTO_EDITING)

        wait_until(
            driver,
            EC.visibility_of_element_located(
                TEAM_PHOTO_LOCATOR
            ),
        )
        print(Texts.LOG_EDIT_SCREEN_IS_LOADED)

        previous_page_source = driver.page_source
        _click_locator_safely(
            driver,
            TEAM_PHOTO_LOCATOR,
            Texts.TEAM_PHOTO_BUTTON_LABEL,
        )
        print(Texts.LOG_CLICKED_TEAM_PHOTO)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
            ),
        )
        print(Texts.LOG_WAITING_3_SECONDS_ON_THE_TEAM_PHOTO_SCREEN)
        time.sleep(3)

        team_photo_page_source = driver.page_source
        driver.back()
        print(Texts.LOG_PRESSED_ANDROID_BACK_EXACTLY_ONCE)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != team_photo_page_source
            ),
        )
        print(Texts.LOG_SCREEN_UPDATED_AFTER_ANDROID_BACK)

        print(Texts.LOG_STARTING_LEFT_TO_RIGHT_TABS_SEQUENCE_AFTER_MEMBERS)
        _click_tabs_through_connections(driver)

        print(Texts.LOG_WAITING_FOR_ADD_BUTTON_TO_BE_VISIBLE_AND)
        previous_page_source = driver.page_source
        _click_locator_safely(
            driver,
            ADD_CONNECTION_BUTTON_LOCATOR,
            Texts.ADD_BUTTON_LABEL,
        )
        print(Texts.LOG_CLICKED_ADD)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.page_source != previous_page_source
                and _visible_connect_buttons(current_driver)
            ),
        )
        print(Texts.LOG_ADD_SCREEN_AND_VISIBLE_CONNECTION_OPTIONS_ARE_LOADED)

        connect_button = None
        for attempt in range(3):
            try:
                connect_button = wait_until(
                    driver,
                    lambda current_driver: next(
                        iter(
                            _visible_connect_buttons(
                                current_driver
                            )
                        ),
                        False,
                    ),
                )
                wait_until(driver, EC.visibility_of(connect_button))
                wait_until(
                    driver,
                    EC.element_to_be_clickable(connect_button),
                )
                connect_button.click()
                print(Texts.LOG_CLICKED_THE_FIRST_VISIBLE_CONNECT_BUTTON)
                break
            except StaleElementReferenceException:
                if attempt == 2:
                    raise
                print(Texts.LOG_VISIBLE_CONNECT_BUTTON_BECAME_STALE_RE_IDENTIFYING_VALUE.format(attempt + 1))

        if connect_button is None:
            raise TimeoutException(Texts.CONNECT_BUTTON_NOT_FOUND)

        wait_until(
            driver,
            lambda current_driver: (
                current_driver.session_id is not None
                and _connect_action_completed(connect_button)
            ),
        )
        print(Texts.LOG_CONNECTION_ACTION_COMPLETED)

        print(Texts.LOG_WAITING_FOR_CONNECTION_CONFIRMATION_POPUP)
        wait_until(
            driver,
            EC.visibility_of_element_located(
                CONFIRM_CONNECTION_BUTTON_LOCATOR
            ),
        )
        _click_locator_safely(
            driver,
            CONFIRM_CONNECTION_BUTTON_LOCATOR,
            Texts.OK_CONFIRMATION_LABEL,
        )
        print(Texts.LOG_CLICKED_OK)

        wait_until(
            driver,
            lambda current_driver: not any(
                _is_displayed(element)
                for element in current_driver.find_elements(
                    *CONFIRM_CONNECTION_BUTTON_LOCATOR
                )
            ),
        )
        print(Texts.LOG_CONFIRMATION_POPUP_CLOSED)

        driver.back()
        print(Texts.LOG_PRESSED_ANDROID_BACK_EXACTLY_ONCE)

        print(Texts.LOG_WAITING_FOR_REQUESTS_TAB_TO_BE_VISIBLE_AND)
        _click_locator_safely(
            driver,
            REQUESTS_TAB_LOCATOR,
            Texts.REQUESTS_TAB_LABEL,
        )
        print(Texts.LOG_CLICKED_REQUESTS)

        print(Texts.LOG_WAITING_3_SECONDS_FOR_REQUESTS_TO_LOAD)
        time.sleep(3)

        print(Texts.LOG_WAITING_FOR_THE_FIRST_VISIBLE_REQUEST_REMOVE_BUTTON)
        _click_first_visible_request_remove(driver)
        print(Texts.LOG_CLICKED_REMOVE_FOR_THE_FIRST_VISIBLE_REQUEST)

        print(Texts.LOG_WAITING_FOR_REMOVE_CONFIRMATION_POPUP)
        wait_until(
            driver,
            EC.visibility_of_element_located(
                CONFIRM_REMOVE_REQUEST_LOCATOR
            ),
        )
        _click_locator_safely(
            driver,
            CONFIRM_REMOVE_REQUEST_LOCATOR,
            Texts.REMOVE_REQUEST_CONFIRMATION_LABEL,
        )
        print(Texts.LOG_CONFIRMED_REQUEST_REMOVAL)

        wait_until(
            driver,
            lambda current_driver: not any(
                _is_displayed(element)
                for element in current_driver.find_elements(
                    *CONFIRM_REMOVE_REQUEST_LOCATOR
                )
            ),
        )
        print(Texts.LOG_REMOVE_CONFIRMATION_POPUP_CLOSED)

        driver.back()
        print(Texts.LOG_PRESSED_ANDROID_BACK_EXACTLY_ONCE_AFTER_REQUEST_REMOVAL)
