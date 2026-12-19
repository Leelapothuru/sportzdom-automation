"""Page object for creating a Carroms doubles match from Play Now."""

from __future__ import annotations

import re
from collections.abc import Callable
from xml.etree import ElementTree

from selenium.common.exceptions import TimeoutException

from pages.badminton_playnow_match_creation_doubles import SetMatchCreationDoubles


class CarromsDoublesMatchCreation(SetMatchCreationDoubles):
    """Create Carroms doubles matches with the shared doubles flow."""

    SELF_TEAM_LOCATORS = ()

    def select_badminton_sport(self) -> None:
        """Override the reference workflow's sport step to select Carroms."""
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

    def complete_match_creation_flow(
        self,
        category: str = "Doubles",
        sets: str = "3",
        ground: str | None = None,
    ) -> None:
        """Execute the Carroms doubles workflow using the shared page actions."""
        if category.casefold() != "doubles":
            raise ValueError("CarromsDoublesMatchCreation requires category='Doubles'")

        if (
            "Play - Carroms" in self.driver.page_source
            or self._is_current_match_setup()
            or "Pick your side" in self.driver.page_source
            or "PLAYER STATS" in self.driver.page_source
            or self._has_visible_element(self.PLAY_ICON)
            or self._has_visible_element(self.HOME_TAB)
            or any(
                self._has_visible_element(locator)
                for locator in self.CURRENT_START_MATCH
            )
        ):
            self._complete_current_doubles_flow(sets)
            return

        super().complete_match_creation_flow(
            category=category,
            sets=sets,
            ground=ground,
        )


SetMatchCreation = CarromsDoublesMatchCreation
