"""Tests for Carroms Play Now singles scheduled-match creation."""

import logging
from pathlib import Path

import pytest
from selenium.common.exceptions import WebDriverException

from pages.carroms_schedule_match_creation_singles import CarromsScheduleMatch


LOGGER = logging.getLogger(__name__)


def test_carroms_schedule_sport_selection_uses_scrollable_picker():
    schedule = CarromsScheduleMatch.__new__(CarromsScheduleMatch)
    clicks = []
    swipes = []

    class Driver:
        sources = iter(
            (
                '<hierarchy bounds="[0,0][720,1570]">'
                '<node content-desc="Carroms" clickable="true" '
                'bounds="[256,1440][464,1570]"/></hierarchy>',
                '<hierarchy bounds="[0,0][720,1570]">'
                '<node content-desc="Carroms" clickable="true" '
                'bounds="[256,618][464,847]"/></hierarchy>',
            )
        )

        @property
        def page_source(self):
            return next(self.sources)

        def get_window_size(self):
            return {"width": 720, "height": 1570}

        def swipe(self, *args):
            swipes.append(args)

        def execute_script(self, script, arguments):
            clicks.append((script, arguments))

    class Wait:
        def until(self, condition, message=""):
            assert condition(None), message

    schedule.driver = Driver()
    schedule.wait = Wait()
    schedule.START_MATCH_LOCATORS = (("test", "start"),)
    schedule._visible_from = lambda locators: (
        locators == schedule.START_MATCH_LOCATORS
    )

    schedule.select_carroms_sport()

    assert len(swipes) == 1
    assert clicks == [
        ("mobile: clickGesture", {"x": 360, "y": 732})
    ]


def test_carroms_schedule_flow_uses_shared_steps_and_confirms(monkeypatch):
    schedule = CarromsScheduleMatch.__new__(CarromsScheduleMatch)
    actions = []

    class ImmediateWait:
        def until(self, condition):
            assert condition(None)
            return True

    class Clickable:
        def click(self):
            actions.append("Schedule for later")

    schedule.wait = ImmediateWait()
    schedule._visible_from = lambda _locators: True
    schedule.navigate_home = lambda: actions.append("Home")
    schedule._click = lambda locator, label: actions.append(label)
    schedule.select_carroms_sport = lambda: actions.append("Carroms")
    schedule._click_first = lambda _locators, label: actions.append(label)
    schedule._scroll_until_visible = lambda _locators, _label: Clickable()
    schedule.select_opponent = lambda: (
        actions.append("opponent"),
        setattr(schedule, "selected_opponent", "player"),
    )
    schedule.select_schedule_datetime = lambda: setattr(schedule, "scheduled_for", "date/time")
    schedule.select_venue = lambda: setattr(schedule, "selected_venue", "venue")
    schedule.select_official = lambda role: setattr(
        schedule,
        "selected_referee" if role == "Referee" else "selected_scorer",
        role,
    )
    schedule._submit_schedule_match = lambda: actions.append("Schedule match")
    schedule.selected_opponent = None
    schedule.selected_venue = None
    schedule.selected_referee = None
    schedule.selected_scorer = None
    schedule.scheduled_for = None

    schedule.complete_flow()

    assert actions[:3] == ["Home", "Home Play icon", "Carroms"]
    assert "Schedule confirmation OK" in actions
    assert actions[-1] == "Home"
    assert schedule.selected_opponent == "player"
    assert schedule.selected_venue == "venue"
    assert schedule.selected_referee == "Referee"
    assert schedule.selected_scorer == "Scorer"
    assert schedule.scheduled_for == "date/time"


@pytest.mark.integration
@pytest.mark.destructive
def test_carroms_schedule_match_flow(driver):
    """Schedule a Carroms singles match with available players and officials."""
    schedule = CarromsScheduleMatch(driver)
    try:
        schedule.complete_flow()
    except Exception:
        LOGGER.exception("Carroms schedule-match integration test failed")
        artifact_dir = Path("screenshots/carroms_schedule")
        artifact_dir.mkdir(parents=True, exist_ok=True)
        try:
            driver.save_screenshot(
                str(artifact_dir / "carroms_schedule_failure.png")
            )
        except (OSError, WebDriverException):
            LOGGER.exception("Could not save Carroms schedule failure screenshot")
        raise

    assert schedule.selected_opponent
    assert schedule.selected_venue
    assert schedule.selected_referee
    assert schedule.selected_scorer
    assert schedule.scheduled_for
