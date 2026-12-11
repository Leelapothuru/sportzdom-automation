"""Integration test for scheduling a badminton singles match."""

import logging
from datetime import datetime, timezone

import pytest
from selenium.common.exceptions import TimeoutException

from pages.badminton_schedule_match import BadmintonScheduleMatch


LOGGER = logging.getLogger(__name__)


def test_schedule_datetime_is_five_minutes_ahead_on_the_same_day():
    now = datetime(2026, 11, 2, 17, 44)

    assert BadmintonScheduleMatch.target_schedule_datetime(now) == datetime(
        2026, 11, 2, 17, 49
    )


def test_schedule_datetime_rounds_up_to_a_full_minute():
    now = datetime(2026, 11, 2, 17, 44, 30)

    assert BadmintonScheduleMatch.target_schedule_datetime(now) == datetime(
        2026, 11, 2, 17, 50
    )


def test_schedule_datetime_uses_safe_next_hour_near_the_hour_boundary():
    assert BadmintonScheduleMatch.target_schedule_datetime(
        datetime(2026, 11, 2, 11, 58)
    ) == datetime(2026, 11, 2, 12, 5)


def test_schedule_datetime_moves_past_the_zero_minute_dial_boundary():
    assert BadmintonScheduleMatch.target_schedule_datetime(
        datetime(2026, 11, 2, 14, 53)
    ) == datetime(2026, 11, 2, 15, 5)


def test_schedule_datetime_that_would_cross_midnight_is_rejected():
    with pytest.raises(ValueError, match="same-day schedule is not possible"):
        BadmintonScheduleMatch.target_schedule_datetime(datetime(2026, 11, 2, 23, 56))


def test_device_time_is_converted_to_local_time_before_scheduling():
    class Device:
        def get_device_time(self):
            return "2026-11-18T07:24:00Z"

    schedule = BadmintonScheduleMatch.__new__(BadmintonScheduleMatch)
    schedule.driver = Device()

    assert schedule._device_now() == datetime(
        2026, 11, 18, 7, 24, tzinfo=timezone.utc
    ).astimezone()


def test_disabled_schedule_button_fails_without_reselecting_datetime():
    schedule = BadmintonScheduleMatch.__new__(BadmintonScheduleMatch)
    schedule.scheduled_for = datetime(2026, 11, 2, 17, 50)
    schedule._visible_element = lambda _locator: False
    changed_datetime = []
    schedule._set_schedule_datetime = changed_datetime.append

    with pytest.raises(TimeoutException, match="left unchanged"):
        schedule._submit_schedule_match()

    assert schedule.scheduled_for == datetime(2026, 11, 2, 17, 50)
    assert changed_datetime == []


def test_select_badminton_sport_uses_visible_sport_without_racket_fallback():
    schedule = BadmintonScheduleMatch.__new__(BadmintonScheduleMatch)
    clicks = []
    schedule._visible_from = lambda locators: (
        "Badminton" if locators == schedule.BADMINTON_LOCATORS else False
    )
    schedule._click_first = lambda _locators, label: clicks.append(label)

    schedule.select_badminton_sport()

    assert clicks == ["Badminton"]


def test_select_badminton_sport_opens_racket_when_sport_is_not_visible():
    schedule = BadmintonScheduleMatch.__new__(BadmintonScheduleMatch)
    racket_open = False
    clicks = []

    def visible_from(locators):
        return (
            "Badminton"
            if racket_open and locators == schedule.BADMINTON_LOCATORS
            else False
        )

    def click_first(_locators, label):
        nonlocal racket_open
        clicks.append(label)
        if label == "Racket category":
            racket_open = True

    schedule._visible_from = visible_from
    schedule._click_first = click_first

    schedule.select_badminton_sport()

    assert clicks == ["Racket category", "Badminton"]


def test_select_opponent_does_not_tap_back_after_confirming_player():
    class ImmediateWait:
        def until(self, condition):
            return condition(None)

    class Driver:
        def execute_script(self, _script, _bounds):
            pass

    class OpponentCard:
        rect = {"x": 0, "y": 0, "width": 100, "height": 100}

    schedule = BadmintonScheduleMatch.__new__(BadmintonScheduleMatch)
    schedule.driver = Driver()
    schedule.wait = ImmediateWait()
    schedule._visible_from = lambda _locators: OpponentCard()
    schedule._select_available_item = lambda _role: "opponent"
    schedule._visible_element = lambda _locator: True
    clicks = []
    schedule._click = lambda _locator, label: clicks.append(label)

    schedule.select_opponent()

    assert clicks == ["Select Player"]


def test_time_picker_selects_hour_and_minute_in_clock_mode():
    class ClockModeButton:
        clicked = False

        def click(self):
            self.clicked = True

    schedule = BadmintonScheduleMatch.__new__(BadmintonScheduleMatch)
    clock_mode = ClockModeButton()
    schedule._visible_element = lambda locator: (
        clock_mode if locator == schedule.TIME_CLOCK_MODE else False
    )
    selections = []
    schedule._click_clock_number = (
        lambda number, *, unit: selections.append((number, unit))
    )
    confirmed = []
    schedule._click_first = lambda _locators, label: confirmed.append(label)

    schedule._set_time_picker(datetime(2026, 11, 2, 14, 26))

    assert clock_mode.clicked
    assert selections == [(14, "hours"), (26, "minutes")]
    assert confirmed == ["Time picker OK"]


def test_24_hour_clock_taps_the_requested_hour_position():
    class HourNumber:
        text = ""
        rect = {"x": 82, "y": 420, "width": 254, "height": 160}

        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

        def get_attribute(self, name):
            return "Select hours 14" if name == "content-desc" else None

    hour_seekbar = HourNumber()
    ok_button = type(
        "OkButton",
        (),
        {
            "rect": {"x": 542, "y": 1204, "width": 128, "height": 96},
            "is_displayed": lambda self: True,
            "is_enabled": lambda self: True,
            "get_attribute": lambda self, name: "OK" if name == "content-desc" else None,
        },
    )()

    class Driver:
        def find_elements(self, _strategy, selector):
            if "SeekBar" in selector:
                return [hour_seekbar]
            if 'description("OK")' in selector:
                return [ok_button]
            return []

        def get_window_size(self):
            return {"width": 720, "height": 1570}

        def execute_script(self, _script, gesture):
            self.gesture = gesture

    class ImmediateWait:
        def until(self, condition):
            return condition(None)

    schedule = BadmintonScheduleMatch.__new__(BadmintonScheduleMatch)
    schedule.driver = Driver()
    schedule.wait = ImmediateWait()

    schedule._click_clock_number(14, unit="hours")

    assert schedule.driver.gesture == {"x": 261, "y": 1092}


def test_clock_picker_taps_the_hour_number_on_the_dial_ring_for_zero_and_twelve():
    class PickerElement:
        def __init__(self, label, rect):
            self.text = ""
            self.label = label
            self.rect = rect

        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

        def get_attribute(self, name):
            return self.label if name == "content-desc" else None

    class Driver:
        def __init__(self, seekbars, ok_button):
            self.seekbars = seekbars
            self.ok_button = ok_button
            self.gestures = []

        def find_elements(self, _strategy, selector):
            if "SeekBar" in selector:
                return self.seekbars
            if "OK" in selector or "Ok" in selector:
                return [self.ok_button]
            return []

        def get_window_size(self):
            return {"width": 720, "height": 1570}

        def execute_script(self, _script, gesture):
            self.gestures.append(gesture)

    class ImmediateWait:
        def until(self, condition):
            result = condition(None)
            assert result
            return result

    hour_seekbar = PickerElement(
        "Select hours 17",
        {"x": 82, "y": 420, "width": 254, "height": 160},
    )
    minute_seekbar = PickerElement(
        "Select minutes 26",
        {"x": 384, "y": 420, "width": 254, "height": 160},
    )
    ok_button = PickerElement("OK", {"x": 542, "y": 1204, "width": 128, "height": 96})
    schedule = BadmintonScheduleMatch.__new__(BadmintonScheduleMatch)
    schedule.driver = Driver([hour_seekbar, minute_seekbar], ok_button)
    schedule.wait = ImmediateWait()

    schedule._click_clock_number(12, unit="hours")
    assert schedule.driver.gestures[-1] == {"x": 360, "y": 1118}

    schedule._click_clock_number(0, unit="hours")
    assert schedule.driver.gestures[-1] == {"x": 360, "y": 722}


@pytest.mark.parametrize("role", ["referee", "scorer"])
def test_official_picker_prefers_user_prefixed_names(role):
    class Candidate:
        def __init__(self, label):
            self.text = label
            self.clicked = False

        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

        def click(self):
            self.clicked = True

    other_candidate = Candidate("1\naria\nPrimary official")
    user_candidate = Candidate("2\nuser944\nPrimary official")

    class Driver:
        page_source = "<hierarchy />"

        def find_elements(self, _strategy, _selector):
            return [other_candidate, user_candidate]

    class ImmediateWait:
        def until(self, condition):
            result = condition(None)
            assert result
            return result

    schedule = BadmintonScheduleMatch.__new__(BadmintonScheduleMatch)
    schedule.driver = Driver()
    schedule.wait = ImmediateWait()

    selected = schedule._select_available_item(role)

    assert selected == user_candidate.text
    assert user_candidate.clicked
    assert not other_candidate.clicked


def test_scorer_picker_skips_an_official_already_selected_as_referee():
    class Candidate:
        def __init__(self, label):
            self.text = label
            self.clicked = False

        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

        def click(self):
            self.clicked = True

    assigned_referee = Candidate("1\nuser123\nPrimary referee")
    available_scorer = Candidate("2\nuser456\nPrimary official")

    class Driver:
        page_source = "<hierarchy />"

        def find_elements(self, _strategy, _selector):
            return [assigned_referee, available_scorer]

    class ImmediateWait:
        def until(self, condition):
            result = condition(None)
            assert result
            return result

    schedule = BadmintonScheduleMatch.__new__(BadmintonScheduleMatch)
    schedule.driver = Driver()
    schedule.wait = ImmediateWait()

    selected = schedule._select_available_item(
        "scorer",
        excluded_usernames={"user123"},
    )

    assert selected == available_scorer.text
    assert available_scorer.clicked
    assert not assigned_referee.clicked


def test_official_picker_ignores_date_and_assigned_official_controls():
    class Candidate:
        def __init__(self, label):
            self.text = label
            self.clicked = False

        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

        def click(self):
            self.clicked = True

    date_card = Candidate("DATE & TIME\nThu, 19 Nov 2026 · 5:05 PM")
    date_picker_control = Candidate("Select year\nNovember 2026")
    venue_card = Candidate("VENUE\nsubba Reddy ground")
    assigned_referee = Candidate(
        "5\nOfficials\nOptional\n1\nuser123\nPrimary referee"
    )
    scorer_card = Candidate("2\nuser456\nPrimary scorer")

    class Driver:
        page_source = "<hierarchy />"

        def find_elements(self, _strategy, _selector):
            return [
                date_card,
                date_picker_control,
                venue_card,
                assigned_referee,
                scorer_card,
            ]

    class ImmediateWait:
        def until(self, condition):
            result = condition(None)
            assert result
            return result

    schedule = BadmintonScheduleMatch.__new__(BadmintonScheduleMatch)
    schedule.driver = Driver()
    schedule.wait = ImmediateWait()

    selected = schedule._select_available_item(
        "scorer",
        excluded_usernames={"user123"},
    )

    assert selected == scorer_card.text
    assert scorer_card.clicked
    assert not date_card.clicked
    assert not date_picker_control.clicked
    assert not venue_card.clicked
    assert not assigned_referee.clicked


def test_official_picker_falls_back_when_no_user_prefixed_name_exists():
    class Candidate:
        def __init__(self, label):
            self.text = label
            self.clicked = False

        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

        def click(self):
            self.clicked = True

    first_candidate = Candidate("1\naria\nPrimary official")
    second_candidate = Candidate("2\nben\nPrimary official")

    class Driver:
        page_source = "<hierarchy />"

        def find_elements(self, _strategy, _selector):
            return [first_candidate, second_candidate]

    class ImmediateWait:
        def until(self, condition):
            result = condition(None)
            assert result
            return result

    schedule = BadmintonScheduleMatch.__new__(BadmintonScheduleMatch)
    schedule.driver = Driver()
    schedule.wait = ImmediateWait()

    selected = schedule._select_available_item("scorer")

    assert selected == first_candidate.text
    assert first_candidate.clicked
    assert not second_candidate.clicked


def test_empty_opponent_picker_fails_with_actionable_message():
    class EmptyPickerDriver:
        page_source = "No connections yet. Connect with players to challenge them."

    schedule = BadmintonScheduleMatch(EmptyPickerDriver())

    with pytest.raises(TimeoutException, match="Add or enable one"):
        schedule._select_available_item("opponent")


def test_scheduled_match_verification_requires_opponent_and_target_date():
    class UpcomingMatchesDriver:
        page_source = (
            '<hierarchy><node content-desc="FRIENDLY MATCH - Men\'s Badminton - '
            '2 NOV - 3:44 PM"><node text="user2026.258"/></node></hierarchy>'
        )

    schedule = BadmintonScheduleMatch(UpcomingMatchesDriver())
    schedule.selected_opponent = "user2026.258"
    schedule.scheduled_for = datetime(2026, 11, 2, 18, 30)

    assert schedule._scheduled_match_is_listed()


def test_complete_flow_returns_home_without_opening_my_matches(monkeypatch):
    schedule = BadmintonScheduleMatch.__new__(BadmintonScheduleMatch)
    actions = []

    class ImmediateWait:
        def until(self, condition):
            return condition(None)

    class Clickable:
        def click(self):
            actions.append("schedule for later")

    schedule.wait = ImmediateWait()
    schedule._visible_from = lambda _locators: True
    schedule.navigate_home = lambda: actions.append("home")
    schedule._click = lambda locator, label: actions.append(label)
    schedule._click_first = lambda _locators, label: actions.append(label)
    schedule._scroll_until_visible = lambda _locators, _label: Clickable()
    schedule.select_opponent = lambda: setattr(schedule, "selected_opponent", "opponent")
    schedule.select_schedule_datetime = lambda: None
    schedule.select_venue = lambda: setattr(schedule, "selected_venue", "venue")
    schedule.select_official = lambda role: setattr(
        schedule,
        "selected_referee" if role == "Referee" else "selected_scorer",
        role,
    )
    schedule._submit_schedule_match = lambda: None
    monkeypatch.setattr(
        schedule,
        "verify_scheduled",
        lambda: pytest.fail("The flow must not open My Matches"),
        raising=False,
    )

    schedule.complete_flow()

    assert actions[0] == "home"
    assert actions[-1] == "home"
    assert actions.count("home") == 2


@pytest.mark.integration
@pytest.mark.destructive
def test_badminton_schedule_match_flow(driver):
    """Schedule a singles match with currently available users and officials."""
    schedule = BadmintonScheduleMatch(driver)
    try:
        schedule.complete_flow()
    except Exception as exc:
        LOGGER.exception("Badminton schedule-match integration test failed")
        schedule.capture_failure_artifacts(exc)
        raise
