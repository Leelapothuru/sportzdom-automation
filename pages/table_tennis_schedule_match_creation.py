"""Page object and entry point for scheduling a Table Tennis singles match."""

from __future__ import annotations

import logging

from appium.webdriver.common.appiumby import AppiumBy

from drivers.driver_manager import get_driver
from pages.badminton_schedule_match import BadmintonScheduleMatch
from utils.safety import require_destructive_opt_in


LOGGER = logging.getLogger(__name__)


class TableTennisScheduleMatch(BadmintonScheduleMatch):
    """Schedule a Table Tennis singles match."""

    RACKET_CATEGORY_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Racket")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Racket")'),
    )
    TABLE_TENNIS_LOCATORS = (
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("Table Tennis")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Table Tennis")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("Table Tennis")'),
        (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Table Tennis")'),
    )
    SCHEDULE_CONFIRMATION_LOCATORS = (
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().descriptionContains("You have Scheduled Match")',
        ),
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().textContains("You have Scheduled Match")',
        ),
    )

    def select_table_tennis_sport(self) -> None:
        """Select Table Tennis from the live Racket sport picker."""
        if not self._visible_from(self.TABLE_TENNIS_LOCATORS):
            self._click_first(self.RACKET_CATEGORY_LOCATORS, "Racket category")
        self._click_first(self.TABLE_TENNIS_LOCATORS, "Table Tennis")

    def _wait_for_schedule_confirmation(self) -> None:
        self.wait.until(
            lambda _driver: self._visible_from(self.SCHEDULE_CONFIRMATION_LOCATORS)
            or False
        )

    def complete_flow(self) -> None:
        """Create a Table Tennis schedule and return to the Home screen."""
        self.navigate_home()
        self._click(self.PLAY, "Home Play icon")
        self.select_table_tennis_sport()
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
        self._wait_for_schedule_confirmation()
        self._click_first(self.OK_LOCATORS, "Schedule confirmation OK")

        assert self.selected_opponent, "No opponent was selected"
        assert self.selected_venue, "No venue was selected"
        assert self.selected_referee, "No referee was selected"
        assert self.selected_scorer, "No scorer was selected"
        self.navigate_home()


def main() -> None:
    """Run and verify Table Tennis scheduled-match creation."""
    require_destructive_opt_in()
    driver = get_driver()
    schedule = TableTennisScheduleMatch(driver)
    try:
        schedule.complete_flow()
        print(
            "Table Tennis match scheduled; confirmation acknowledged: "
            f"opponent={schedule.selected_opponent}, "
            f"venue={schedule.selected_venue}, "
            f"referee={schedule.selected_referee}, "
            f"scorer={schedule.selected_scorer}, "
            f"scheduled_for={schedule.scheduled_for}"
        )
    except Exception as exc:
        LOGGER.exception("Table Tennis schedule-match flow failed")
        schedule.capture_failure_artifacts(
            exc,
            directory="screenshots/table_tennis_schedule",
        )
        raise
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
