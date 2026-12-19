"""Page object for scheduling a Carroms singles match."""

from __future__ import annotations

import re
from collections.abc import Callable
from xml.etree import ElementTree

from selenium.common.exceptions import TimeoutException

from pages.badminton_schedule_match import BadmintonScheduleMatch


class CarromsScheduleMatch(BadmintonScheduleMatch):
    """Create a Carroms singles match using the shared schedule workflow."""

    def select_carroms_sport(self) -> None:
        """Scroll to and tap the visible Carroms tile in the sport picker."""
        self._select_carroms_from_picker(
            lambda: self._visible_from(self.START_MATCH_LOCATORS),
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

    def complete_flow(self) -> None:
        """Schedule a Carroms singles match and acknowledge its confirmation."""
        self.navigate_home()
        self._click(self.PLAY, "Home Play icon")
        self.select_carroms_sport()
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
        assert self.scheduled_for, "No schedule date and time were selected"
        self.navigate_home()


SetMatchCreation = CarromsScheduleMatch
