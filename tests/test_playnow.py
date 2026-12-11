"""Parameterized single-sport PlayNow match-creation workflow."""

import os
import re
from urllib.parse import urlsplit

import pytest
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import InvalidSessionIdException, TimeoutException

from config import settings
from pages.login_page import LoginPage
from pages.playnow_match_page import PLAYNOW_SPORTS, PlayNowMatchPage
from utils.driver_setup import attach_driver, get_driver


FEATURE = "playnow_match_creation"
SPORT_NAMES = tuple(PLAYNOW_SPORTS)
PLAYNOW_AUTHENTICATED_MARKERS = (
    *(f"Play - {sport.name}" for sport in PLAYNOW_SPORTS.values()),
    "Select Whom To Play",
    "1000 PARTICIPANTS",
    "Match Confirmation",
)
PLAYER_PREFIX = os.getenv("SPORTZDOM_PLAYER_PREFIX", "user").strip()
RUN_DESTRUCTIVE = (
    os.getenv("SPORTZDOM_RUN_DESTRUCTIVE", "").strip().casefold() == "true"
)


def _is_playnow_authenticated_screen(driver):
    source = driver.page_source.casefold()
    return any(marker.casefold() in source for marker in PLAYNOW_AUTHENTICATED_MARKERS)


def _session_id_from_environment():
    session_url = os.getenv("SPORTZDOM_APPIUM_SESSION_URL", "").strip()
    if session_url:
        parsed = urlsplit(session_url)
        match = re.search(r"/session/([^/]+)/?$", parsed.path)
        if not parsed.scheme or not parsed.netloc or match is None:
            pytest.fail(
                "SPORTZDOM_APPIUM_SESSION_URL must end with /session/<session-id>"
            )
        server_path = parsed.path[:match.start()].rstrip("/")
        settings.APPIUM_URL = f"{parsed.scheme}://{parsed.netloc}{server_path}"
        return match.group(1)

    session_id = os.getenv(
        "SPORTZDOM_APPIUM_SESSION_ID", settings.APPIUM_SESSION_ID
    ).strip()
    return session_id or None


@pytest.fixture(scope="class")
def playnow_page(sport_name):
    previous_appium_url = settings.APPIUM_URL
    driver = None
    created_session = False
    try:
        session_id = _session_id_from_environment()
        if session_id is None:
            driver = get_driver()
            created_session = True
        else:
            driver = attach_driver(session_id)
        state = LoginPage(driver).app_state()
        if state == "unknown" and _is_playnow_authenticated_screen(driver):
            state = "signed_in"
        if state != "signed_in":
            pytest.skip(
                "The Sportzdom app must be signed in before running this flow "
                f"(detected state: {state})."
            )
        yield PlayNowMatchPage(driver, PLAYNOW_SPORTS[sport_name])
    finally:
        if created_session and driver is not None:
            try:
                driver.quit()
            except InvalidSessionIdException:
                pass
        settings.APPIUM_URL = previous_appium_url


@pytest.fixture(scope="class")
def flow_state():
    return {}


@pytest.mark.parametrize(
    "sport_name", SPORT_NAMES, ids=SPORT_NAMES, scope="class"
)
@pytest.mark.incremental
@pytest.mark.skipif(
    not RUN_DESTRUCTIVE,
    reason=(
        "This flow changes follows and creates a match. Set "
        "SPORTZDOM_RUN_DESTRUCTIVE=true to run against a test account."
    ),
)
class TestRunningAndSwimmingPlayNow:
    def test_sport_navigation_and_play_now_setup(
        self, playnow_page, sport_name
    ):
        page = playnow_page
        page.go_to_home()
        page.open_play()
        page.verify_sport_categories()
        page.select_sport_from_play()
        page.verify_sport_membership_toggle()

        page.open_shop_and_return()
        page.open_rules_and_wiki_and_return()
        page.return_to_play()
        page.select_sport_from_play()

        page.open_participation_screen()
        assert not page.is_continue_enabled(), (
            "Continue was enabled without a Play now or Schedule selection"
        )
        page.select_play_now()
        page.continue_to_player_mode()
        page.driver.back()
        page._wait_for_text("Select Whom To Play")
        assert page.play_now_continue_enabled(), (
            "Play now selection was not retained after Android Back"
        )
        page.continue_to_player_mode()

        player_mode = os.getenv(
            "SPORTZDOM_PLAYNOW_PLAYER_MODE", "yes"
        ).strip().casefold()
        if player_mode not in ("yes", "no"):
            pytest.fail("SPORTZDOM_PLAYNOW_PLAYER_MODE must be 'yes' or 'no'")
        page.select_player_mode(playing=player_mode == "yes")
        assert f"Play - {page.sport.name}" in page.driver.page_source
        assert not page.create_button_enabled(), (
            "Create match was enabled before participants and event details"
        )

    def test_player_search_and_participant_removal(
        self, playnow_page, flow_state
    ):
        if not PLAYER_PREFIX:
            pytest.fail("SPORTZDOM_PLAYER_PREFIX cannot be empty")

        page = playnow_page
        initial_names = page._participant_names(page.driver.page_source)
        page.open_participant_picker()
        page.verify_player_search(PLAYER_PREFIX)
        page.add_players_to_total(
            total=5,
            prefix=PLAYER_PREFIX,
            picker_open=True,
            initial_names=initial_names,
            verify_search=False,
        )

        page.driver.back()
        page._wait_for_text(f"Play - {page.sport.name}")
        selected_names = page._participant_names(page.driver.page_source)
        assert len(selected_names) == 5, (
            f"Expected five total participants, found {selected_names}"
        )

        seed = int(os.getenv("SPORTZDOM_RANDOM_SEED", "0"))
        removed_name = page.remove_random_participant(seed=seed)
        remaining_names = page._participant_names(page.driver.page_source)
        assert removed_name not in remaining_names
        assert len(remaining_names) == 4
        page._wait_for_text(f"Play - {page.sport.name}")

        flow_state["participants"] = remaining_names

    def test_match_configuration_and_place_search(self, playnow_page, flow_state):
        page = playnow_page
        assert len(flow_state.get("participants", [])) == 4, (
            "Participant removal did not finish before match configuration"
        )
        page.select_subcategory(page.sport.default_subcategory)
        page.enter_event_distance(page.sport.distance_meters)

        selected_place = page.search_place_and_select()
        page.open_new_place_form_and_return()
        place_label = page._place_card_label()
        assert selected_place in place_label, (
            f"Selected {page.sport.place_type.lower()} was not retained: {place_label}"
        )
        assert page.event_distance() == page.sport.distance_meters
        assert page.create_button_enabled(), (
            "Create match remained disabled after participants and required "
            "event/place details were selected"
        )

        page.click_button("Create match")
        confirmation = page._wait_for_text("Match Confirmation")
        assert page.sport.name in confirmation
        assert selected_place in confirmation
        assert all(
            name in confirmation for name in flow_state["participants"]
        ), "Match Confirmation did not retain all four selected participants"
        flow_state["place"] = selected_place

    def test_assign_officials_and_start_match(self, playnow_page, flow_state):
        page = playnow_page
        participants = flow_state.get("participants", [])
        assert len(participants) == 4, (
            "Four participants are required after removing one participant"
        )

        page.assign_scorer(participants[0])
        page.assign_referee(participants[1])
        page.assign_judge(participants[2])

        confirmation = page.driver.page_source
        for role, name in zip(
            ("Scorer", "Referee", "Judge"), participants[:3]
        ):
            assert role.casefold() in confirmation.casefold()
            assert name.casefold() in confirmation.casefold()

        live_source = page.start_playing()
        assert page.sport.name in live_source
        assert "Live" in live_source

    @pytest.mark.known_defect
    @pytest.mark.validation
    def test_invalid_distance_does_not_enable_create_match(self, playnow_page):
        page = playnow_page
        page.go_to_home()
        page.open_sport()
        page.open_participation_screen()
        page.continue_with_play_now(playing=False)
        page.select_subcategory(page.sport.default_subcategory)
        page.add_players_to_total(total=2, prefix=PLAYER_PREFIX)
        page.enter_event_distance("abc")
        page.select_first_place()
        assert not page.create_button_enabled(), (
            "A non-numeric event distance enabled Create match"
        )

        page.enter_event_distance("0")
        assert not page.create_button_enabled(), (
            "A zero distance must not enable Create match"
        )


@pytest.mark.parametrize("sport_name", SPORT_NAMES, ids=SPORT_NAMES)
def test_unknown_subcategory_is_rejected_without_app_interaction(sport_name):
    page = PlayNowMatchPage(driver=object(), sport=PLAYNOW_SPORTS[sport_name])

    with pytest.raises(ValueError, match="Unsupported .* subcategory"):
        page.select_subcategory("not a real subcategory")


def test_select_subcategory_scrolls_to_hidden_option():
    class FakeOption:
        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

    option = FakeOption()

    class FakeDriver:
        option_visible = False

        def find_elements(self, by, value):
            if value == "freestyle" and self.option_visible:
                return [option]
            return []

    driver = FakeDriver()
    page = PlayNowMatchPage(driver, PLAYNOW_SPORTS["swimming"])
    clicked = []
    page._click = lambda locator: clicked.append(locator)

    def scroll_down(direction):
        assert direction == "down"
        if len(scrolls) == 11:
            driver.option_visible = True
        scrolls.append(direction)
        return True

    scrolls = []
    page._scroll = scroll_down
    page.select_subcategory("freestyle")

    assert clicked == [(AppiumBy.ACCESSIBILITY_ID, "freestyle")]
    assert len(scrolls) == 12


def test_select_subcategory_rechecks_when_scroll_reaches_end():
    class FakeOption:
        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

    option = FakeOption()

    class FakeDriver:
        option_visible = False

        def find_elements(self, by, value):
            if value == "freestyle" and self.option_visible:
                return [option]
            return []

    driver = FakeDriver()
    page = PlayNowMatchPage(driver, PLAYNOW_SPORTS["swimming"])
    clicked = []

    def scroll_to_end(direction):
        assert direction == "down"
        driver.option_visible = True
        return False

    page._scroll = scroll_to_end
    page._click = lambda locator: clicked.append(locator)
    page.select_subcategory("freestyle")

    assert clicked == [(AppiumBy.ACCESSIBILITY_ID, "freestyle")]


def test_event_distance_scrolls_into_view():
    class FakeField:
        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

    field = FakeField()

    class FakeDriver:
        field_visible = False

        def find_elements(self, by, value):
            if value == "android.widget.EditText" and self.field_visible:
                return [field]
            return []

    driver = FakeDriver()
    page = PlayNowMatchPage(driver, PLAYNOW_SPORTS["running"])
    scrolls = []

    def scroll_down(direction):
        if len(scrolls) == 11:
            driver.field_visible = True
        scrolls.append(direction)
        return True

    page._scroll = scroll_down

    assert page._scroll_to_event_distance() is field
    assert len(scrolls) == 12


def test_event_distance_is_rechecked_when_scroll_reaches_end():
    class FakeField:
        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

    field = FakeField()

    class FakeDriver:
        field_visible = False

        def find_elements(self, by, value):
            if value == "android.widget.EditText" and self.field_visible:
                return [field]
            return []

    driver = FakeDriver()
    page = PlayNowMatchPage(driver, PLAYNOW_SPORTS["running"])
    scrolls = []

    def scroll_to_end(direction):
        assert direction == "down"
        scrolls.append(direction)
        driver.field_visible = True
        return False

    page._scroll = scroll_to_end

    assert page._scroll_to_event_distance() is field
    assert scrolls == ["down"]


def test_place_search_does_not_accept_distance_field():
    class FakeField:
        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

        def get_attribute(self, name):
            return "" if name == "hint" else None

    field = FakeField()

    class FakeDriver:
        def find_elements(self, by, value):
            return [field] if value == "android.widget.EditText" else []

    page = PlayNowMatchPage(
        FakeDriver(),
        PLAYNOW_SPORTS["running"],
    )

    assert page._search_field_with_search_hint() is None
    with pytest.raises(AssertionError, match="search hint"):
        page._search_field(require_search_hint=True)


def test_place_search_query_uses_verified_field_without_hiding_keyboard():
    class FakeField:
        value = ""

        def click(self):
            pass

        def clear(self):
            self.value = ""

        def send_keys(self, value):
            self.value = value

        def get_attribute(self, name):
            return self.value if name == "text" else None

    class FakeDriver:
        keyboard_hidden = False
        page_source = "<hierarchy />"

        def is_keyboard_shown(self):
            return True

        def hide_keyboard(self):
            self.keyboard_hidden = True

    driver = FakeDriver()
    field = FakeField()
    page = PlayNowMatchPage(driver, PLAYNOW_SPORTS["running"])

    class ImmediateWait:
        def until(self, condition, message=""):
            assert condition(driver), message

    page.wait = ImmediateWait()

    page.enter_search_query(
        "venue",
        require_search_hint=True,
        search_field=field,
    )

    assert field.value == "venue"
    assert not driver.keyboard_hidden


def test_place_card_label_decodes_accessibility_line_breaks():
    class FakeDriver:
        page_source = (
            '<hierarchy><node content-desc="3&#10;Where&#10;VENUE&#10;'
            'St.joseph&#10;Dafa, Kutch, Gujarat" displayed="true" />'
            "</hierarchy>"
        )

    page = PlayNowMatchPage(
        FakeDriver(),
        PLAYNOW_SPORTS["running"],
    )

    assert "St.joseph" in page._place_card_label()


def test_dismiss_keyboard_if_shown():
    class FakeDriver:
        keyboard_shown = True

        def is_keyboard_shown(self):
            return self.keyboard_shown

        def hide_keyboard(self):
            self.keyboard_shown = False

    driver = FakeDriver()
    page = PlayNowMatchPage(driver, PLAYNOW_SPORTS["running"])

    class ImmediateWait:
        def until(self, condition, message=""):
            assert condition(driver), message

    page.wait = ImmediateWait()
    page._dismiss_keyboard_if_shown()

    assert not driver.keyboard_shown


def test_returning_from_ground_registration_dismisses_keyboard():
    class FakeDriver:
        page_source = "Grounds Registration"
        keyboard_shown = False

        def back(self):
            self.page_source = "Play - Running"
            self.keyboard_shown = True

        def is_keyboard_shown(self):
            return self.keyboard_shown

        def hide_keyboard(self):
            self.keyboard_shown = False

    driver = FakeDriver()
    page = PlayNowMatchPage(driver, PLAYNOW_SPORTS["running"])
    page._scroll_to_place_card = lambda: "place card"
    page._click = lambda locator: None
    page._wait_for_source_change = lambda source: driver.page_source
    page._wait_for_text = lambda text: driver.page_source

    class ImmediateWait:
        def until(self, condition, message=""):
            assert condition(driver), message

    page.wait = ImmediateWait()

    page.open_new_place_form_and_return()

    assert not driver.keyboard_shown


def test_official_snackbar_is_dragged_down_after_five_second_wait(monkeypatch):
    class FakeSnackbar:
        rect = {"x": 0, "y": 2175, "width": 1080, "height": 177}
        visible = True

        def is_displayed(self):
            return self.visible

    snackbar = FakeSnackbar()

    class FakeDriver:
        swipe_args = None

        def find_elements(self, by, value):
            return [snackbar] if value == "Judge set." and snackbar.visible else []

        def get_window_size(self):
            return {"height": 2400}

        def swipe(self, *args):
            self.swipe_args = args
            snackbar.visible = False

    driver = FakeDriver()
    timeouts = []

    class FakeWait:
        def __init__(self, wait_driver, timeout):
            assert wait_driver is driver
            timeouts.append(timeout)

        def until(self, condition, message=""):
            result = condition(driver)
            if not result:
                raise TimeoutException(message)
            return result

    monkeypatch.setattr("pages.playnow_match_page.WebDriverWait", FakeWait)
    page = PlayNowMatchPage(driver, PLAYNOW_SPORTS["running"])
    timeouts.clear()

    page._wait_for_official_snackbar_to_dismiss("judge")

    assert timeouts == [1, 5, 2]
    assert driver.swipe_args is not None
    assert driver.swipe_args[3] <= 2399
    assert not snackbar.visible


def test_start_playing_waits_for_live_score_page_snapshot():
    transitioning_source = (
        '<hierarchy><node content-desc="Running" />'
        '<node content-desc="Live" /></hierarchy>'
    )
    live_score_source = (
        '<hierarchy><node content-desc="Running" />'
        '<node content-desc="Live" />'
        '<node content-desc="Score&#10;Tab 2 of 6" selected="true" />'
        "</hierarchy>"
    )

    class FakeDriver:
        sources = iter((transitioning_source, live_score_source))

        @property
        def page_source(self):
            return next(self.sources, live_score_source)

    driver = FakeDriver()
    page = PlayNowMatchPage(driver, PLAYNOW_SPORTS["running"])
    page._scroll_to_button = lambda label: None
    page._click = lambda locator: None

    class SequentialWait:
        def until(self, condition, message=""):
            for _ in range(2):
                result = condition(driver)
                if result:
                    return result
            raise AssertionError(message)

    page.wait = SequentialWait()

    result = page.start_playing()

    assert result == live_score_source


def test_missing_session_id_starts_and_closes_new_session(monkeypatch):
    monkeypatch.delenv("SPORTZDOM_APPIUM_SESSION_URL", raising=False)
    monkeypatch.delenv("SPORTZDOM_APPIUM_SESSION_ID", raising=False)
    monkeypatch.setattr(settings, "APPIUM_SESSION_ID", "")

    class FakeDriver:
        closed = False

        def quit(self):
            self.closed = True

    class SignedInApp:
        def __init__(self, driver):
            self.driver = driver

        def app_state(self):
            return "signed_in"

    driver = FakeDriver()
    monkeypatch.setitem(globals(), "get_driver", lambda: driver)
    monkeypatch.setitem(globals(), "LoginPage", SignedInApp)

    fixture = playnow_page.__wrapped__("running")
    page = next(fixture)
    assert page.driver is driver

    fixture.close()
    assert driver.closed


def test_sport_membership_toggle_uses_checked_state():
    class FakeSwitch:
        checked = True

        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

        def click(self):
            self.checked = not self.checked

        def get_attribute(self, name):
            if name == "checked":
                return str(self.checked).lower()
            if name == "selected":
                return "false"
            return None

    switch = FakeSwitch()

    class FakeDriver:
        def find_elements(self, by, value):
            return [switch] if value == "Show in Your sports" else []

    page = PlayNowMatchPage(
        driver=FakeDriver(),
        sport=PLAYNOW_SPORTS["running"],
    )

    assert page.toggle_sport_membership() is False
    assert page.toggle_sport_membership() is True


def test_source_change_wait_returns_updated_hierarchy():
    class FakeDriver:
        page_source = "<hierarchy>destination</hierarchy>"

    class ImmediateWait:
        def until(self, condition):
            return condition(page.driver)

    page = PlayNowMatchPage(
        driver=FakeDriver(),
        sport=PLAYNOW_SPORTS["running"],
    )
    page.wait = ImmediateWait()

    assert (
        page._wait_for_source_change("<hierarchy>origin</hierarchy>")
        == "<hierarchy>destination</hierarchy>"
    )


def test_remove_controls_map_to_removable_participant_rows():
    participants = ["current-player", "user969", "user451", "user640"]

    assert PlayNowMatchPage._removable_participant_names(
        participants, 3
    ) == ["user969", "user451", "user640"]
    assert PlayNowMatchPage._removable_participant_names(
        participants, 4
    ) == participants

    with pytest.raises(AssertionError, match="remove controls"):
        PlayNowMatchPage._removable_participant_names(participants, 5)


def test_playnow_screen_counts_as_signed_in_without_home_navigation():
    class FakeDriver:
        page_source = (
            '<hierarchy><node content-desc="Play - Running"/></hierarchy>'
        )

    assert _is_playnow_authenticated_screen(FakeDriver())
