"""Integration flow for creating a badminton doubles match with Play Now."""

import pytest

import pages.badminton_playnow_match_creation_doubles as doubles_module
from pages.badminton_playnow_match_creation_doubles import SetMatchCreationDoubles


@pytest.mark.parametrize(
    "visible_home_locator",
    [
        SetMatchCreationDoubles.PLAY_ICON,
        SetMatchCreationDoubles.HOME_TAB,
    ],
)
def test_home_screen_uses_current_doubles_flow(monkeypatch, visible_home_locator):
    class Driver:
        page_source = "Home"

    match_creation = SetMatchCreationDoubles(Driver())
    current_flow_calls = []
    monkeypatch.setattr(
        match_creation,
        "_has_visible_element",
        lambda locator: locator == visible_home_locator,
    )
    monkeypatch.setattr(
        match_creation,
        "_complete_current_doubles_flow",
        lambda sets: current_flow_calls.append(sets),
    )

    match_creation.complete_match_creation_flow(category="Doubles", sets="3")

    assert current_flow_calls == ["3"]


def test_sport_selection_uses_current_doubles_flow_when_start_match_appears(monkeypatch):
    class Driver:
        page_source = "Loading"

    match_creation = SetMatchCreationDoubles(Driver())
    current_flow_calls = []
    monkeypatch.setattr(match_creation, "_has_visible_element", lambda _locator: False)
    monkeypatch.setattr(match_creation, "close_ad_loading", lambda: None)
    monkeypatch.setattr(match_creation, "click_play_icon", lambda: None)
    monkeypatch.setattr(
        match_creation,
        "select_badminton_sport",
        lambda: setattr(match_creation, "_has_visible_element", lambda locator: locator in match_creation.CURRENT_START_MATCH),
    )
    monkeypatch.setattr(
        match_creation,
        "_complete_current_doubles_flow",
        lambda sets: current_flow_calls.append(sets),
    )
    monkeypatch.setattr(
        match_creation,
        "click_play_button_after_card_flip",
        lambda: pytest.fail("Legacy Play-card flow should not be used"),
    )

    match_creation.complete_match_creation_flow(category="Doubles", sets="3")

    assert current_flow_calls == ["3"]


def test_current_doubles_setup_is_recognized_after_ground_selection():
    class Driver:
        page_source = (
            '<hierarchy><node content-desc="2&#10;Teams&#10;VS"/>'
            '<node content-desc="4&#10;Where&#10;VENUE&#10;St.joseph"/>'
            '<node content-desc="Create match"/></hierarchy>'
        )

    match_creation = SetMatchCreationDoubles(Driver())

    assert match_creation._is_current_match_setup()


@pytest.mark.parametrize("role", ["self", "opponent"])
def test_current_team_selection_does_not_navigate_back(monkeypatch, role):
    class Element:
        def __init__(self, label):
            self.label = label
            self.rect = {"x": 0, "y": 0, "width": 100, "height": 100}

        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

        def click(self):
            pass

    class Driver:
        page_source = ""

        def find_elements(self, *locator):
            if locator == self.card_locator:
                return [self.card]
            if locator[-1] == 'new UiSelector().clickable(true)':
                return [self.team]
            return []

        def execute_script(self, *_args):
            pass

    driver = Driver()
    match_creation = SetMatchCreationDoubles(driver)
    driver.card_locator = (
        match_creation.CURRENT_SELF_TEAM_CARD
        if role == "self"
        else match_creation.CURRENT_OPPONENT_TEAM_CARD
    )
    driver.card = Element(f"{role.title()}\nSELECT")
    driver.team = Element("Team\nAlpha\n2 members")

    class Wait:
        def until(self, condition):
            return condition(driver)

    match_creation.wait = Wait()
    clicked_locators = []
    monkeypatch.setattr(match_creation, "_opponent_team_requires_change", lambda: False)
    monkeypatch.setattr(match_creation, "_label", lambda element: element.label)
    monkeypatch.setattr(
        match_creation,
        "_click",
        lambda locator: clicked_locators.append(locator),
    )
    monkeypatch.setattr(
        match_creation,
        "click_back_button",
        lambda: pytest.fail("Team selection must not navigate back"),
    )

    assert match_creation._select_current_team(role) == "Alpha"
    assert clicked_locators == [match_creation.CURRENT_SELECT_TEAM]


def test_available_team_selection_does_not_navigate_back(monkeypatch):
    class Element:
        label = "Team Alpha"

        def click(self):
            pass

    team = Element()
    confirmation = Element()
    match_creation = SetMatchCreationDoubles(object())
    clicked_locators = []

    class Wait:
        def __init__(self, _driver, _timeout):
            pass

        def until(self, condition):
            return condition(None)

    monkeypatch.setattr(doubles_module, "WebDriverWait", Wait)
    monkeypatch.setattr(
        doubles_module.EC,
        "element_to_be_clickable",
        lambda locator: lambda _driver: (
            team
            if locator in match_creation.SELF_TEAM_LOCATORS
            else confirmation
        ),
    )
    monkeypatch.setattr(match_creation, "_click", clicked_locators.append)
    monkeypatch.setattr(match_creation, "_label", lambda element: element.label)
    monkeypatch.setattr(
        match_creation,
        "click_back_button",
        lambda: pytest.fail("Team selection must not navigate back"),
    )

    assert match_creation.select_available_team("self") == "Team Alpha"
    assert clicked_locators == [match_creation.SELECT_TEAM_SECTION]


@pytest.mark.integration
@pytest.mark.destructive
def test_badminton_playnow_match_creation_doubles(driver):
    """Create a doubles match with available self and opponent teams."""
    match_creation = SetMatchCreationDoubles(driver)

    match_creation.complete_match_creation_flow(category="Doubles", sets="3")

    assert match_creation.verify_doubles_match_ui() is True
