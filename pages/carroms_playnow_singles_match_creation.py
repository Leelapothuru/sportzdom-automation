"""Page object for creating a Carroms singles match from Play Now."""

from __future__ import annotations

import re
from collections.abc import Callable
from xml.etree import ElementTree

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException

from pages.badminton_playnow_match_creation_singles import (
    SetMatchCreation as BadmintonSetMatchCreation,
)


class CarromsMatchCreation(BadmintonSetMatchCreation):
    """Create Carroms singles matches with the shared set-match flow."""

    def select_carroms_sport(self) -> None:
        """Scroll to and tap the visible Carroms tile in the sport picker."""
        self._select_carroms_from_picker(
            lambda: any(
                self._has_visible_element(locator)
                for locator in self.CURRENT_START_MATCH
            ),
        )

    def _select_carroms_from_picker(
        self,
        is_match_setup_visible: Callable[[], bool],
    ) -> None:
        window = self.driver.get_window_size()
        for attempt in range(8):
            root = ElementTree.fromstring(self.driver.page_source)
            for node in root.iter():
                if (
                    node.attrib.get("content-desc", "").casefold() != "carroms"
                    or node.attrib.get("clickable", "false").casefold() != "true"
                    or node.attrib.get("displayed", "true").casefold() != "true"
                ):
                    continue
                bounds = re.fullmatch(
                    r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                    node.attrib.get("bounds", ""),
                )
                if not bounds:
                    continue
                left, top, right, bottom = map(int, bounds.groups())
                if bottom >= window["height"] - 110:
                    continue
                self.driver.execute_script(
                    "mobile: clickGesture",
                    {"x": (left + right) // 2, "y": (top + bottom) // 2},
                )
                self.wait.until(
                    lambda _driver: is_match_setup_visible(),
                    "Carroms sport details did not open",
                )
                return

            if attempt < 7:
                self.driver.swipe(
                    window["width"] // 2,
                    round(window["height"] * 0.87),
                    window["width"] // 2,
                    round(window["height"] * 0.51),
                    400,
                )

        raise TimeoutException(
            "Carroms was not visible in the Play sport picker; "
            "refusing to select another sport."
        )

    def select_badminton_sport(self) -> None:
        """Keep the inherited workflow's sport-selection step on Carroms."""
        self.select_carroms_sport()

    def _is_current_flow_screen(self) -> bool:
        source = self.driver.page_source
        return "Play - Carroms" in source or any(
            label in source
            for label in (
                "Select Whom To Play",
                "Choose a category",
                "New match",
                "Pick an opponent",
                "Start a match",
                "PLAYER STATS",
                "1 PLAYER",
            )
        )

    def complete_match_creation_flow(
        self,
        category: str = "Singles",
        opponent: str | None = None,
        sets: str = "3",
        ground: str | None = None,
        match_type: str = "Male",
    ) -> None:
        """Run the current Play Now flow and verify match creation."""
        self._complete_current_match_creation_flow(
            category,
            sets,
            match_type,
            ground,
        )

    def _complete_current_match_creation_flow(
        self,
        category: str,
        sets: str,
        match_type: str = "Male",
        ground: str | None = None,
    ) -> None:
        """Create a Carroms singles match through the current app screens."""
        self.close_ad_loading()
        source = self.driver.page_source
        if "PLAYER STATS" in source or "1 PLAYER" in source:
            self._select_current_opponent()
            source = self.driver.page_source

        if not self._is_current_match_setup() and "Select Whom To Play" not in source:
            if "1 PLAYER" not in source:
                if any(
                    self._has_visible_element(locator)
                    for locator in self.CURRENT_START_MATCH
                ):
                    self._click_first_visible(self.CURRENT_START_MATCH, "Start a match")
                else:
                    if self._has_visible_element(self.HOME_TAB):
                        self._click(self.HOME_TAB)
                    if not self._has_visible_element(self.PLAY_ICON):
                        self.driver.back()
                    self._click(self.PLAY_ICON)
                    self.select_carroms_sport()
                    self._click_first_visible(self.CURRENT_START_MATCH, "Start a match")

        if not self._is_current_match_setup():
            if "Select Whom To Play" in self.driver.page_source:
                self._click(self.CURRENT_PLAY_NOW_OPTION)
                self._click(self.CURRENT_CONTINUE_PLAY_NOW)

        if not self._is_current_match_setup():
            self.wait.until(lambda _driver: self._is_current_match_setup())

        if category.casefold() != "singles":
            raise ValueError("The Carroms Play Now flow supports Singles only")
        if match_type.casefold() not in ("male", "mixed"):
            raise ValueError("match_type must be 'Male' or 'Mixed'")

        if self._has_visible_element(self.SINGLES_OPTION):
            self._click(self.SINGLES_OPTION)
        type_locator = (
            self.CURRENT_MALE_OPTION
            if match_type.casefold() == "male"
            else self.CURRENT_MIXED_OPTION
        )
        if self._has_visible_element(type_locator):
            self._click(type_locator)

        self._select_current_opponent()
        set_locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().description("{sets} sets")',
        )
        self._click(set_locator)
        self.selected_ground = self._select_current_ground(ground)
        self._create_screen_source = self.driver.page_source
        self._click(self.CURRENT_CREATE_BUTTON)
        self.wait.until(
            lambda _driver: not self._has_visible_element(self.CURRENT_CREATE_BUTTON)
        )
        if not self.verify_match_created():
            raise TimeoutException(
                "Carroms match creation completed without a verifiable success screen"
            )

        print(
            "Carroms Play Now match created: "
            f"category={category}, type={match_type}, "
            f"opponent={self.selected_opponent}, sets={sets}, "
            f"ground={self.selected_ground}"
        )
