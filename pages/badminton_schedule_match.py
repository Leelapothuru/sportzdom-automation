"""Page object for scheduling a badminton singles match."""

from __future__ import annotations

import logging
import math
import os
import re
import traceback
from datetime import datetime, timedelta
from xml.etree import ElementTree

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.configuration import (
    get_short_wait_timeout_seconds,
    get_wait_timeout_seconds,
)


LOGGER = logging.getLogger(__name__)


class BadmintonScheduleMatch:
    """Create a badminton match scheduled shortly ahead."""

    PLAY = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Play\nPlay")')
    BADMINTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Badminton")',
    )
    RACKET_CATEGORY_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Racket")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Racket")'),
    )
    BADMINTON_LOCATORS = (
        BADMINTON,
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Badminton")'),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().descriptionContains("Badminton")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().textContains("Badminton")',
        ),
    )
    START_MATCH_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Start a Match")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Start a Match")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("Start a Match")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Start a Match")'),
    )
    SCHEDULE_FOR_LATER = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Schedule for later\nPick a date and time, invite players and officials")',
    )
    CONTINUE_TO_SCHEDULE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Continue to schedule")',
    )
    SINGLES = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Singles")')
    OPPONENT = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Opponent\nSelect\nTap Opponent to pick who you play against.")',
    )
    OPPONENT_LOCATORS = (
        OPPONENT,
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().descriptionContains("Tap Opponent to pick who you play against.")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().textContains("Tap Opponent to pick who you play against.")',
        ),
    )
    SELECT_PLAYER = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Select Player")',
    )
    BACK_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.widget.Button")',
    )
    HOME_TAB = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Home\nHome")',
    )
    THREE_SETS = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("3 sets")')
    DATE_TIME = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("DATE & TIME\nTap to choose")',
    )
    DATE_TIME_LOCATORS = (
        DATE_TIME,
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("DATE & TIME")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("DATE & TIME")'),
    )
    VENUE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("VENUE\nTap to choose")',
    )
    VENUE_LOCATORS = (
        VENUE,
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("VENUE")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("VENUE")'),
    )
    REFEREE = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Referee")')
    REFEREE_LOCATORS = (
        REFEREE,
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("Referee")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Referee")'),
    )
    SCORER = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Scorer")')
    SCORER_LOCATORS = (
        SCORER,
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("Scorer")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Scorer")'),
    )
    SELECT_OFFICIAL = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Select official")',
    )
    SELECT_OFFICIAL_LOCATORS = (
        SELECT_OFFICIAL,
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Select Official")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("Select official")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select official")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select Official")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Select official")'),
    )
    SCHEDULE_MATCH = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Schedule match")',
    )
    OK_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("OK")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Ok")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("OK")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Ok")'),
    )
    CANCEL_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("CANCEL")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Cancel")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("CANCEL")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Cancel")'),
    )
    NEXT_MONTH = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Next month")',
    )
    TIME_CLOCK_MODE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Switch to clock mode")',
    )
    PROFILE_ICON = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("U")')
    PROFILE_ICON_LOCATORS = (
        PROFILE_ICON,
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().className("android.widget.ImageView").clickable(true).instance(0)',
        ),
    )
    MY_MATCHES = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("My Matches")')
    UPCOMING_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionStartsWith("Upcoming")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textStartsWith("Upcoming")'),
    )

    def __init__(self, driver, timeout: float | None = None):
        self.driver = driver
        self.timeout = get_wait_timeout_seconds() if timeout is None else timeout
        self.wait = WebDriverWait(driver, self.timeout)
        self.selected_opponent: str | None = None
        self.selected_venue: str | None = None
        self.selected_referee: str | None = None
        self.selected_scorer: str | None = None
        self.scheduled_for: datetime | None = None

    def _visible_element(self, locator):
        for element in self.driver.find_elements(*locator):
            try:
                if element.is_displayed() and element.is_enabled():
                    return element
            except StaleElementReferenceException:
                continue
        return False

    def _visible_from(self, locators):
        for locator in locators:
            element = self._visible_element(locator)
            if element:
                return element
        return False

    def _click(self, locator, label: str | None = None) -> None:
        try:
            self.wait.until(EC.element_to_be_clickable(locator)).click()
        except TimeoutException as exc:
            raise TimeoutException(f"{label or locator} was not clickable") from exc

    def _click_first(self, locators, label: str) -> None:
        for locator in locators:
            try:
                WebDriverWait(self.driver, get_short_wait_timeout_seconds()).until(
                    EC.element_to_be_clickable(locator)
                ).click()
                return
            except TimeoutException:
                continue
        raise TimeoutException(f"{label} was not clickable")

    def select_badminton_sport(self) -> None:
        """Select Badminton from the live sport picker without assuming an instance index."""
        if not self._visible_from(self.BADMINTON_LOCATORS):
            self._click_first(self.RACKET_CATEGORY_LOCATORS, "Racket category")
        self._click_first(self.BADMINTON_LOCATORS, "Badminton")

    def _scroll_until_visible(self, locators, label: str, max_swipes: int = 5):
        window = self.driver.get_window_size()
        x = window["width"] // 2
        upper_bound = int(window["height"] * 0.12)
        lower_bound = int(window["height"] * 0.82)
        for _ in range(max_swipes):
            element = self._visible_from(locators)
            if element:
                bounds = element.rect
                center_y = bounds["y"] + bounds["height"] // 2
                if upper_bound <= center_y <= lower_bound:
                    return element

            center_y = bounds["y"] + bounds["height"] // 2 if element else lower_bound + 1
            start_y, end_y = (
                (int(window["height"] * 0.34), int(window["height"] * 0.78))
                if center_y < upper_bound
                else (int(window["height"] * 0.78), int(window["height"] * 0.34))
            )
            self.driver.swipe(
                x,
                start_y,
                x,
                end_y,
                450,
            )

        element = self._visible_from(locators)
        if element:
            bounds = element.rect
            center_y = bounds["y"] + bounds["height"] // 2
            if upper_bound <= center_y <= lower_bound:
                return element
        raise TimeoutException(f"{label} was not visible after scrolling")

    @staticmethod
    def _element_label(element) -> str:
        return (
            element.text
            or element.get_attribute("content-desc")
            or ""
        ).strip()

    @staticmethod
    def _is_selection_control(label: str) -> bool:
        normalized = re.sub(r"\s+", " ", label).strip().lower()
        return normalized in {
            "select",
            "select player",
            "select official",
            "select ground",
            "select venue",
            "ok",
            "cancel",
            "back",
            "close",
            "search",
            "referee",
            "scorer",
        }

    def _select_available_item(
        self,
        role: str,
        *,
        excluded_usernames: set[str] | None = None,
    ) -> str:
        """Select a visible picker card without tapping unrelated form controls."""
        page_source = self.driver.page_source.lower()
        excluded_usernames = {
            username.casefold() for username in (excluded_usernames or set())
        }
        excluded_candidate_seen = False
        empty_picker_messages = {
            "opponent": ("no connections yet", "no available opponents", "no players found"),
            "venue": ("no grounds available", "no venues available", "no grounds found"),
            "referee": ("no referees available", "no officials available"),
            "scorer": ("no scorers available", "no officials available"),
        }
        if any(message in page_source for message in empty_picker_messages[role]):
            raise TimeoutException(
                f"No available {role} is listed. Add or enable one in the signed-in account."
            )

        locators = (
            (
                AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().clickable(true)',
            ),
        )

        def find_candidate(_driver):
            nonlocal excluded_candidate_seen
            candidates = []
            for locator in locators:
                for element in self.driver.find_elements(*locator):
                    try:
                        if not element.is_displayed() or not element.is_enabled():
                            continue
                        label = self._element_label(element)
                        usernames = {
                            line.strip().casefold()
                            for line in label.splitlines()
                            if line.strip().casefold().startswith("user")
                        }
                        if usernames & excluded_usernames:
                            excluded_candidate_seen = True
                            continue
                        normalized_label = re.sub(r"\s+", " ", label).casefold()
                        if role in {"referee", "scorer"} and not any(
                            marker in normalized_label
                            for marker in (role, "primary official")
                        ):
                            continue
                        if (
                            label
                            and "\n" in label
                            and not self._is_selection_control(label)
                            and not any(
                                message in label.lower()
                                for message in empty_picker_messages[role]
                            )
                        ):
                            candidates.append((element, label))
                    except StaleElementReferenceException:
                        continue
            if not candidates:
                return False
            if role in {"referee", "scorer"}:
                def is_user_candidate(candidate):
                    return any(
                        line.strip().lower().startswith("user")
                        for line in candidate[1].splitlines()
                    )

                user_candidate = next(
                    (candidate for candidate in candidates if is_user_candidate(candidate)),
                    None,
                )
                if user_candidate:
                    return user_candidate
            return candidates[0]

        try:
            element, label = self.wait.until(find_candidate)
        except TimeoutException as exc:
            if excluded_candidate_seen:
                raise TimeoutException(
                    f"No distinct {role} was available; the listed official is already assigned."
                ) from exc
            raise TimeoutException(f"No available {role} was visible in the picker") from exc

        element.click()
        if role == "opponent":
            identity = next(
                (
                    line
                    for line in label.splitlines()
                    if any(character.isalpha() for character in line)
                    and any(character.isdigit() for character in line)
                ),
                "",
            )
            self.selected_opponent = identity or label
        return label or f"available {role}"

    def select_opponent(self) -> None:
        opponent_card = self.wait.until(
            lambda _driver: self._visible_from(self.OPPONENT_LOCATORS)
        )
        bounds = opponent_card.rect
        self.driver.execute_script(
            "mobile: clickGesture",
            {
                "x": bounds["x"] + round(bounds["width"] * 0.76),
                "y": bounds["y"] + round(bounds["height"] * 0.69),
            },
        )
        self._select_available_item("opponent")
        self._click(self.SELECT_PLAYER, "Select Player")
        self.wait.until(lambda _driver: self._visible_element(self.THREE_SETS))

    def select_venue(self) -> None:
        venue = self._scroll_until_visible(self.VENUE_LOCATORS, "Venue picker")
        bounds = venue.rect
        self.driver.execute_script(
            "mobile: clickGesture",
            {
                "x": bounds["x"] + bounds["width"] // 2,
                "y": bounds["y"] + bounds["height"] // 2,
            },
        )
        self.selected_venue = self._select_available_item("venue")
        self._scroll_until_visible(self.REFEREE_LOCATORS, "Referee")

    def _set_date_picker(self, target: datetime) -> None:
        date_label = f"{target.strftime('%B')} {target.day}, {target.year}"
        day_locators = (
            (
                AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().className("android.widget.Button")'
                f'.descriptionContains("{date_label}")',
            ),
            (
                AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().className("android.widget.Button")'
                f'.textContains("{date_label}")',
            ),
        )
        day = self._visible_from(day_locators)
        if not day:
            self._click(self.NEXT_MONTH, "Next month in date picker")
            day = self.wait.until(lambda _driver: self._visible_from(day_locators))
        day.click()
        self._click_first(self.OK_LOCATORS, "Date picker OK")

    def _set_time_picker(self, target: datetime) -> None:
        clock_mode = self._visible_element(self.TIME_CLOCK_MODE)
        if clock_mode:
            clock_mode.click()

        self._click_clock_number(target.hour, unit="hours")
        self._click_clock_number(target.minute, unit="minutes")
        self._click_first(self.OK_LOCATORS, "Time picker OK")

    def _click_clock_number(self, number: int, *, unit: str) -> None:
        if unit not in {"hours", "minutes"}:
            raise ValueError(f"Unsupported time-picker unit: {unit}")
        limit = 24 if unit == "hours" else 60
        if not 0 <= number < limit:
            raise ValueError(f"Invalid {unit} value: {number}")

        selector = "Select hours " if unit == "hours" else "Select minutes "
        seekbar = self.wait.until(
            lambda _driver: next(
                (
                    element
                    for element in self.driver.find_elements(
                        AppiumBy.ANDROID_UIAUTOMATOR,
                        'new UiSelector().className("android.widget.SeekBar")',
                    )
                    if self._element_label(element).startswith(selector)
                    and element.is_displayed()
                ),
                False,
            )
        )

        radius = seekbar.rect["width"]
        ok_button = self._visible_from(self.OK_LOCATORS)
        if not radius or not ok_button:
            raise TimeoutException("Time picker dial geometry was not available")

        window = self.driver.get_window_size()
        dial_center_x = window["width"] // 2
        dial_center_y = ok_button.rect["y"] - round(radius * 1.12)
        if unit == "hours":
            angle = number * 15
        else:
            angle = number * 6

        radians = math.radians(angle)
        dial_radius = radius * 0.78
        self.driver.execute_script(
            "mobile: clickGesture",
            {
                "x": round(dial_center_x + math.sin(radians) * dial_radius),
                "y": round(dial_center_y - math.cos(radians) * dial_radius),
            },
        )

    def select_schedule_datetime(self) -> None:
        self.scheduled_for = self.target_schedule_datetime(self._device_now())
        self._set_schedule_datetime(self.scheduled_for)

    def _set_schedule_datetime(self, target: datetime) -> None:
        self._scroll_until_visible(self.DATE_TIME_LOCATORS, "Date & Time").click()
        self._set_date_picker(target)
        self._set_time_picker(target)
        self.wait.until(
            lambda _driver: all(
                label not in self.driver.page_source.upper()
                for label in ("SELECT DATE", "SELECT TIME")
            )
        )

    @staticmethod
    def target_schedule_datetime(now: datetime | None = None) -> datetime:
        """Return a safe same-day target at least five minutes ahead."""
        now = now or datetime.now().astimezone()
        if now.minute >= 50:
            target = now.replace(
                minute=0,
                second=0,
                microsecond=0,
            ) + timedelta(hours=1, minutes=5)
            if target.date() != now.date():
                raise ValueError(
                    "A time five minutes ahead would fall on the next day; "
                    "the requested same-day schedule is not possible."
                )
            return target

        target = now + timedelta(minutes=5)
        if target.second or target.microsecond:
            target = target.replace(second=0, microsecond=0) + timedelta(minutes=1)
        if target.date() != now.date():
            raise ValueError(
                "A time five minutes ahead would fall on the next day; "
                "the requested same-day schedule is not possible."
            )
        return target

    def _device_now(self) -> datetime:
        device_time = self.driver.get_device_time()
        return datetime.fromisoformat(
            device_time.replace("Z", "+00:00")
        ).astimezone()

    def _submit_schedule_match(self) -> None:
        button = self._visible_element(self.SCHEDULE_MATCH)
        if not button:
            raise TimeoutException(
                "Schedule match is disabled. The selected date and time were left unchanged; "
                "verify the required match details and that the selected time is still valid."
            )
        button.click()

    def _dismiss_schedule_picker_if_open(self) -> None:
        for _ in range(2):
            source = self.driver.page_source.upper()
            if not any(label in source for label in ("SELECT DATE", "SELECT TIME")):
                return
            cancel = self._visible_from(self.CANCEL_LOCATORS)
            if cancel:
                cancel.click()
            else:
                self.driver.back()
            self.wait.until(
                lambda _driver: all(
                    label not in self.driver.page_source.upper()
                    for label in ("SELECT DATE", "SELECT TIME")
                )
            )
        raise TimeoutException("Android date/time picker remained open")

    def select_official(self, role: str) -> str:
        if role not in {"Referee", "Scorer"}:
            raise ValueError(f"Unsupported official role: {role}")

        self._dismiss_schedule_picker_if_open()
        role_locators = self.REFEREE_LOCATORS if role == "Referee" else self.SCORER_LOCATORS
        self._scroll_until_visible(role_locators, role).click()
        if role == "Referee":
            self._click_first(self.OK_LOCATORS, "Referee confirmation")
        excluded_usernames = (
            {
                match.group(0).casefold()
                for match in re.finditer(r"\buser[\w.]*\b", self.selected_referee or "", re.IGNORECASE)
            }
            if role == "Scorer"
            else None
        )
        selected = self._select_available_item(
            role.lower(),
            excluded_usernames=excluded_usernames,
        )
        self._click_first(self.SELECT_OFFICIAL_LOCATORS, "Select official")
        self._click(self.BACK_BUTTON, "Back button")
        if role == "Referee":
            self._scroll_until_visible(self.SCORER_LOCATORS, "Scorer")
        if role == "Referee":
            self.selected_referee = selected
        else:
            self.selected_scorer = selected
        return selected

    def navigate_home(self, max_back_actions: int = 5) -> None:
        """Return to the Home screen when Appium preserved a prior app screen."""
        app_package = os.getenv("SPORTZDOM_APP_PACKAGE", "com.sportzdom.app")
        window = self.driver.get_window_size()
        for _ in range(max_back_actions):
            if self._visible_element(self.PLAY):
                return
            if self.driver.current_package != app_package:
                self.driver.activate_app(app_package)
                continue

            source = self.driver.page_source.lower()
            if "select date" in source or "select time" in source or "android.widget.edittext" in source:
                self.driver.back()
            else:
                header_back = None
                for button in self.driver.find_elements(
                    AppiumBy.ANDROID_UIAUTOMATOR,
                    'new UiSelector().className("android.widget.Button")',
                ):
                    bounds = button.rect
                    if (
                        button.is_displayed()
                        and button.is_enabled()
                        and bounds["x"] <= 4
                        and bounds["y"] < window["height"] * 0.2
                        and bounds["width"] < window["width"] * 0.2
                    ):
                        header_back = button
                        break
                home_tab = self._visible_element(self.HOME_TAB)
                if header_back:
                    header_back.click()
                elif home_tab:
                    home_tab.click()
                else:
                    self.driver.back()
            try:
                WebDriverWait(self.driver, get_short_wait_timeout_seconds()).until(
                    lambda _driver: self._visible_element(self.PLAY)
                )
                return
            except TimeoutException:
                continue
        try:
            self.wait.until(lambda _driver: self._visible_element(self.PLAY))
        except TimeoutException as exc:
            raise TimeoutException(
                "Home screen Play icon was not visible after returning from the prior screen"
            ) from exc

    def _scheduled_match_is_listed(self) -> bool:
        if not (self.selected_opponent and self.scheduled_for):
            return False

        day = self.scheduled_for.day
        month = self.scheduled_for.strftime("%b").upper()
        date_pattern = re.compile(rf"\b0?{day}\s+{month}\b", re.IGNORECASE)
        root = ElementTree.fromstring(self.driver.page_source)
        for node in root.iter():
            label = " ".join(
                (node.attrib.get(key) or "").strip()
                for key in ("text", "content-desc")
            )
            if (
                "badminton" not in label.lower()
                or not date_pattern.search(label)
            ):
                continue
            card_content = " ".join(
                (descendant.attrib.get(key) or "").strip()
                for descendant in node.iter()
                for key in ("text", "content-desc")
            )
            if self.selected_opponent.lower() in card_content.lower():
                return True
        return False

    def verify_scheduled(self) -> bool:
        """Verify the new badminton match in My Matches > Upcoming."""
        self._click_first(self.PROFILE_ICON_LOCATORS, "Profile")
        self._click(self.MY_MATCHES, "My Matches")
        self._click_first(self.UPCOMING_LOCATORS, "Upcoming matches")
        try:
            return bool(self.wait.until(lambda _driver: self._scheduled_match_is_listed()))
        except TimeoutException:
            return False

    def complete_flow(self) -> None:
        self.navigate_home()
        self._click(self.PLAY, "Home Play icon")
        self.select_badminton_sport()
        self._click_first(self.START_MATCH_LOCATORS, "Start a Match")

        self._scroll_until_visible((self.SCHEDULE_FOR_LATER,), "Schedule for later").click()
        self._click(self.CONTINUE_TO_SCHEDULE, "Continue to schedule")
        self._click(self.SINGLES, "Singles")
        self.wait.until(lambda _driver: self._visible_from(self.OPPONENT_LOCATORS))
        self.select_opponent()
        self._click(self.THREE_SETS, "3 sets")
        self.select_schedule_datetime()
        self.select_venue()
        self.select_official("Referee")
        self.select_official("Scorer")
        self._submit_schedule_match()
        self._click_first(self.OK_LOCATORS, "Schedule confirmation OK")

        assert self.selected_opponent, "No opponent was selected"
        assert self.selected_venue, "No venue was selected"
        assert self.selected_referee, "No referee was selected"
        assert self.selected_scorer, "No scorer was selected"
        self.navigate_home()

    def capture_failure_artifacts(
        self,
        error: BaseException,
        directory: str = "screenshots",
    ) -> None:
        """Save the device screenshot, hierarchy, and traceback after a failure."""
        from pathlib import Path

        artifact_dir = Path(directory)
        artifact_dir.mkdir(parents=True, exist_ok=True)
        try:
            (artifact_dir / "badminton_schedule_failure.log").write_text(
                "".join(traceback.format_exception(error)),
                encoding="utf-8",
            )
        except OSError:
            LOGGER.exception("Could not save badminton schedule failure log")
        try:
            self.driver.save_screenshot(str(artifact_dir / "badminton_schedule_failure.png"))
        except (OSError, WebDriverException):
            LOGGER.exception("Could not save badminton schedule failure screenshot")
        try:
            source = self.driver.page_source
            root = ElementTree.fromstring(source)
            (artifact_dir / "badminton_schedule_failure.xml").write_text(
                ElementTree.tostring(root, encoding="unicode"),
                encoding="utf-8",
            )
        except (OSError, ElementTree.ParseError, WebDriverException):
            LOGGER.exception("Could not save badminton schedule failure UI hierarchy")
