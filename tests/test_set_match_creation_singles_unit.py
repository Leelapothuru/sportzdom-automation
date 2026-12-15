import pytest
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException

from pages.badminton_playnow_match_creation_singles import SetMatchCreation

THREE_SETS_OPTION = (
    AppiumBy.ANDROID_UIAUTOMATOR,
    'new UiSelector().description("3 sets")',
)


class _Driver:
    page_source = "Match setup Create match"


class _ImmediateWait:
    def __init__(self, driver):
        self.driver = driver

    def until(self, condition, message=""):
        result = condition(self.driver)
        if not result:
            raise TimeoutException(message)
        return result


class _OpponentCard:
    rect = {"x": 32, "y": 622, "width": 656, "height": 506}

    def is_displayed(self):
        return True

    def is_enabled(self):
        return True


class _OpponentPickerDriver(_Driver):
    def __init__(self):
        self.page_source = (
            "Match setup Create match user2026.20 "
            "Tap Opponent to pick who you play against."
        )
        self.opponent_card = _OpponentCard()

    def find_elements(self, by, value):
        if (by, value) == SetMatchCreation.CURRENT_OPPONENT_CARD_LABEL:
            return [self.opponent_card]
        return []

    def execute_script(self, _script, _coordinates):
        self.page_source = "Opponent 2 PLAYERS"


class _VenueOption:
    def __init__(self, label, on_click=None):
        self.text = label
        self.on_click = on_click

    def is_displayed(self):
        return True

    def is_enabled(self):
        return True

    def get_attribute(self, _name):
        return None

    def click(self):
        if self.on_click:
            self.on_click()


class _OpponentOption(_VenueOption):
    def __init__(self, label, enabled=True):
        super().__init__(label)
        self.enabled = enabled
        self.clicked = False

    def is_enabled(self):
        return self.enabled

    def click(self):
        self.clicked = True


class _OpponentListDriver(_Driver):
    def __init__(self, options):
        self.page_source = "Opponent 3 PLAYERS"
        self.options = options

    def find_elements(self, by, value):
        if value == 'new UiSelector().clickable(true)':
            return self.options
        return []


class _VenuePickerDriver(_Driver):
    def __init__(self):
        self.page_source = "Venue picker"
        self.venue_card = _VenueOption("Where VENUE Tap to choose")
        self.options = [
            _VenueOption("subba Reddy ground\nKalluru, Kurnool"),
            _VenueOption(
                "brindavan\nKalluru, Kurnool",
                lambda: setattr(self, "page_source", "Match setup Create match"),
            ),
        ]

    def find_elements(self, by, value):
        if (by, value) in SetMatchCreation.CURRENT_VENUE_LOCATORS:
            return [self.venue_card]
        if value == 'new UiSelector().clickable(true)':
            return self.options
        return []


@pytest.mark.parametrize(
    ("match_type", "type_locator"),
    [
        ("Male", SetMatchCreation.CURRENT_MALE_OPTION),
        ("Mixed", SetMatchCreation.CURRENT_MIXED_OPTION),
    ],
)
def test_current_singles_flow_selects_category_opponent_type_and_sets(
    monkeypatch, match_type, type_locator
):
    match_creation = SetMatchCreation(_Driver())
    match_creation.wait = _ImmediateWait(match_creation.driver)
    clicked = []
    steps = []
    created = False

    def has_visible_element(locator):
        if locator == SetMatchCreation.CURRENT_CREATE_BUTTON:
            return not created
        return locator in {
            SetMatchCreation.SINGLES_OPTION,
            SetMatchCreation.CURRENT_MALE_OPTION,
            SetMatchCreation.CURRENT_MIXED_OPTION,
            THREE_SETS_OPTION,
        }

    def click(locator):
        nonlocal created
        clicked.append(locator)
        steps.append(locator)
        if locator == SetMatchCreation.CURRENT_CREATE_BUTTON:
            created = True

    monkeypatch.setattr(match_creation, "close_ad_loading", lambda: None)
    monkeypatch.setattr(match_creation, "_has_visible_element", has_visible_element)
    monkeypatch.setattr(match_creation, "_click", click)
    monkeypatch.setattr(
        match_creation,
        "_select_current_opponent",
        lambda: steps.append("opponent"),
    )
    monkeypatch.setattr(
        match_creation,
        "_select_current_ground",
        lambda ground: steps.append(("ground", ground)) or "brindavan",
    )
    monkeypatch.setattr(match_creation, "verify_match_created", lambda: True)

    match_creation._complete_current_match_creation_flow(
        "Singles", "3", match_type, "brindavan"
    )

    assert clicked == [
        SetMatchCreation.SINGLES_OPTION,
        type_locator,
        THREE_SETS_OPTION,
        SetMatchCreation.CURRENT_CREATE_BUTTON,
    ]
    assert steps == [
        SetMatchCreation.SINGLES_OPTION,
        type_locator,
        "opponent",
        THREE_SETS_OPTION,
        ("ground", "brindavan"),
        SetMatchCreation.CURRENT_CREATE_BUTTON,
    ]


def test_current_ground_selection_scrolls_opens_venue_and_selects_requested_ground():
    driver = _VenuePickerDriver()
    match_creation = SetMatchCreation(driver)
    match_creation.wait = _ImmediateWait(driver)

    selected_ground = match_creation._select_current_ground("brindavan")

    assert selected_ground == "brindavan"
    assert match_creation.selected_ground == "brindavan"
    assert driver.page_source == "Match setup Create match"


def test_current_opponent_requires_selection_to_be_retained_on_setup():
    driver = _OpponentPickerDriver()
    match_creation = SetMatchCreation(driver)
    clicks = []

    class TimeoutOnFalseWait:
        def __init__(self, _driver):
            pass

        def until(self, condition, message=""):
            result = condition(driver)
            if not result:
                raise TimeoutException(message)
            return result

    def has_visible_element(locator):
        return locator == SetMatchCreation.CURRENT_PLAYER_STATS_CLOSE

    def select_first_opponent():
        match_creation.selected_opponent = "user2026.258"
        driver.page_source = "PLAYER STATS user2026.258"

    def click(locator):
        clicks.append(locator)
        driver.page_source = "Opponent 2 PLAYERS"

    def click_back():
        clicks.append(SetMatchCreation.BACK_BUTTON)
        driver.page_source = "Match setup Create match"

    match_creation._has_visible_element = has_visible_element
    match_creation.wait = TimeoutOnFalseWait(driver)
    match_creation._click = click
    match_creation._select_first_current_opponent = select_first_opponent
    match_creation.click_back_button = click_back

    with pytest.raises(
        TimeoutException,
        match="The opponent was not retained on the match setup screen",
    ):
        match_creation._select_current_opponent()

    assert match_creation.selected_opponent == "user2026.258"
    assert clicks == [
        SetMatchCreation.CURRENT_PLAYER_STATS_CLOSE,
        SetMatchCreation.BACK_BUTTON,
    ]


def test_current_opponent_stats_use_the_visible_select_button():
    driver = _OpponentPickerDriver()
    driver.page_source = "PLAYER STATS user220"
    match_creation = SetMatchCreation(driver)
    match_creation.wait = _ImmediateWait(driver)
    select_locator = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Select")',
    )
    clicks = []

    match_creation._has_visible_element = lambda locator: locator == select_locator

    def click(locator):
        clicks.append(locator)
        driver.page_source = "Match setup Create match user220"

    match_creation._click = click

    match_creation._select_current_opponent()

    assert clicks == [select_locator]
    assert match_creation.selected_opponent == "user220"
    assert match_creation._is_current_opponent_selected()


def test_current_opponent_picker_recognizes_search_list_without_player_count():
    driver = _Driver()
    driver.page_source = (
        'content-desc=" Opponent" hint="Search by name, ID or city" '
        'content-desc="RECENT OPPONENTS"'
    )
    match_creation = SetMatchCreation(driver)

    assert match_creation._is_current_opponent_picker()


def test_match_setup_opponent_placeholder_is_not_mistaken_for_picker():
    driver = _Driver()
    driver.page_source = (
        "Match setup Create match Tap Opponent to pick who you play against."
    )
    match_creation = SetMatchCreation(driver)

    assert not match_creation._is_current_opponent_picker()


def test_current_opponent_picker_selects_first_available_named_player():
    options = [
        _OpponentOption("Hidden Player", enabled=False),
        _OpponentOption("3 PLAYERS"),
        _OpponentOption("A\nAva Stone\nKalluru, Kurnool"),
        _OpponentOption("Liam Chen"),
    ]
    driver = _OpponentListDriver(options)
    match_creation = SetMatchCreation(driver)
    match_creation.wait = _ImmediateWait(driver)
    match_creation._has_visible_element = lambda _locator: False

    match_creation._select_first_current_opponent()

    assert match_creation.selected_opponent == "Ava Stone"
    assert [option.clicked for option in options] == [False, False, True, False]


def test_current_opponent_picker_prefers_player_name_starting_with_user():
    options = [
        _OpponentOption("Ava Stone"),
        _OpponentOption("U\nW\nuser2026.258\n6mo ago"),
        _OpponentOption("Liam Chen"),
    ]
    driver = _OpponentListDriver(options)
    match_creation = SetMatchCreation(driver)
    match_creation.wait = _ImmediateWait(driver)
    match_creation._has_visible_element = lambda _locator: False

    match_creation._select_first_current_opponent()

    assert match_creation.selected_opponent == "user2026.258"
    assert [option.clicked for option in options] == [False, True, False]


def test_current_opponent_stats_close_returns_to_match_setup():
    driver = _Driver()
    driver.page_source = "PLAYER STATS user2026.258"
    match_creation = SetMatchCreation(driver)
    match_creation.wait = _ImmediateWait(driver)
    clicks = []

    def has_visible_element(locator):
        return locator == SetMatchCreation.CURRENT_PLAYER_STATS_CLOSE

    def click(locator):
        clicks.append(locator)
        driver.page_source = "Opponent 2 PLAYERS"

    def click_back():
        clicks.append(SetMatchCreation.BACK_BUTTON)
        driver.page_source = "Match setup Create match user2026.258"

    match_creation._has_visible_element = has_visible_element
    match_creation._click = click
    match_creation.click_back_button = click_back

    match_creation._select_current_opponent()

    assert match_creation.selected_opponent == "user2026.258"
    assert clicks == [
        SetMatchCreation.CURRENT_PLAYER_STATS_CLOSE,
        SetMatchCreation.BACK_BUTTON,
    ]


def test_match_confirmation_with_scorer_prompt_verifies_creation():
    driver = _Driver()
    driver.page_source = (
        "Match Confirmation Match readiness Select scorer user2026.258"
    )
    match_creation = SetMatchCreation(driver)
    match_creation.selected_opponent = "user2026.258"

    assert match_creation.verify_match_created() is True


def test_current_singles_flow_rejects_unsupported_match_type():
    match_creation = SetMatchCreation(_Driver())
    match_creation.close_ad_loading = lambda: None

    with pytest.raises(ValueError, match="match_type must be"):
        match_creation._complete_current_match_creation_flow("Singles", "3", "Women")
