"""Unit and integration tests for creating a Carroms singles match with Play Now."""

from appium.webdriver.common.appiumby import AppiumBy
import pytest

from pages.carroms_playnow_singles_match_creation import CarromsMatchCreation


def test_carroms_singles_flow_selects_requested_set_count():
    match_creation = CarromsMatchCreation.__new__(CarromsMatchCreation)
    actions = []

    class Driver:
        page_source = ""

    class ImmediateWait:
        def until(self, condition, message=""):
            assert condition(match_creation.driver), message

    match_creation.driver = Driver()
    match_creation.wait = ImmediateWait()
    match_creation.close_ad_loading = lambda: None
    match_creation._is_current_match_setup = lambda: True
    match_creation._has_visible_element = lambda _locator: False
    match_creation._select_current_opponent = lambda: setattr(
        match_creation, "selected_opponent", "opponent"
    )
    match_creation._select_current_ground = lambda _ground: "ground"
    match_creation._click = actions.append
    match_creation.verify_match_created = lambda: True

    match_creation._complete_current_match_creation_flow("Singles", "3")

    assert actions == [
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().description("3 sets")',
        ),
        match_creation.CURRENT_CREATE_BUTTON,
    ]


def test_carroms_singles_picker_scrolls_to_visible_tile_before_tapping():
    match_creation = CarromsMatchCreation.__new__(CarromsMatchCreation)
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
    match_creation._has_visible_element = lambda _locator: True

    match_creation.select_carroms_sport()

    assert len(swipes) == 1
    assert clicks == [
        ("mobile: clickGesture", {"x": 360, "y": 732})
    ]


@pytest.mark.integration
@pytest.mark.destructive
def test_carroms_playnow_singles_match_creation(driver):
    """Create and verify a Carroms singles match."""
    match_creation = CarromsMatchCreation(driver)

    match_creation.complete_match_creation_flow(
        category="Singles",
        sets="3",
        match_type="Male",
    )

    assert match_creation.verify_match_created() is True
