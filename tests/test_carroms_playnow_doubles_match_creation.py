"""Unit and integration tests for creating a Carroms doubles match with Play Now."""

import logging
from pathlib import Path

import pytest
from selenium.common.exceptions import WebDriverException

from pages.carroms_playnow_doubles_match_creation import (
    CarromsDoublesMatchCreation,
)

LOGGER = logging.getLogger(__name__)


class _Driver:
    page_source = "Play - Carroms"


def test_carroms_doubles_sport_selection_uses_scrollable_picker():
    match_creation = CarromsDoublesMatchCreation.__new__(
        CarromsDoublesMatchCreation
    )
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

    match_creation.driver = Driver()
    match_creation.wait = Wait()
    match_creation.CURRENT_START_MATCH = (("test", "start"),)
    match_creation._has_visible_element = lambda _locator: True

    match_creation.select_badminton_sport()

    assert len(swipes) == 1
    assert clicks == [
        ("mobile: clickGesture", {"x": 360, "y": 732})
    ]


def test_carroms_screen_uses_shared_current_doubles_flow(monkeypatch):
    match_creation = CarromsDoublesMatchCreation(_Driver())
    calls = []
    monkeypatch.setattr(
        match_creation,
        "_complete_current_doubles_flow",
        lambda sets: calls.append(sets),
    )

    match_creation.complete_match_creation_flow(category="Doubles", sets="5")

    assert calls == ["5"]


def test_carroms_flow_rejects_non_doubles_category():
    match_creation = CarromsDoublesMatchCreation(_Driver())

    with pytest.raises(ValueError, match="category='Doubles'"):
        match_creation.complete_match_creation_flow(category="Singles")


@pytest.mark.integration
@pytest.mark.destructive
def test_carroms_playnow_doubles_match_creation(driver):
    """Create and verify a Carroms doubles match with a dedicated test account."""
    match_creation = CarromsDoublesMatchCreation(driver)
    try:
        match_creation.complete_match_creation_flow(category="Doubles", sets="3")
        assert match_creation.verify_doubles_match_ui() is True
    except Exception:
        Path("screenshots").mkdir(exist_ok=True)
        try:
            driver.save_screenshot(
                "screenshots/carroms_playnow_doubles_match_creation_failure.png"
            )
        except WebDriverException:
            LOGGER.exception("Could not save Carroms doubles failure screenshot")
        raise
