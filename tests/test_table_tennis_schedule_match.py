from datetime import datetime

import pytest

from pages.table_tennis_schedule_match_creation import TableTennisScheduleMatch


def test_schedule_datetime_is_five_minutes_ahead_on_the_same_day():
    now = datetime(2026, 11, 5, 14, 43)

    assert TableTennisScheduleMatch.target_schedule_datetime(now) == datetime(
        2026, 11, 5, 14, 48
    )


def test_schedule_datetime_rounds_up_to_a_full_minute():
    now = datetime(2026, 11, 5, 14, 43, 30)

    assert TableTennisScheduleMatch.target_schedule_datetime(now) == datetime(
        2026, 11, 5, 14, 49
    )


def test_schedule_datetime_that_would_cross_midnight_is_rejected():
    with pytest.raises(ValueError, match="same-day schedule is not possible"):
        TableTennisScheduleMatch.target_schedule_datetime(
            datetime(2026, 11, 5, 23, 55)
        )


def test_schedule_confirmation_waits_for_the_success_popup():
    class ImmediateWait:
        def until(self, condition):
            assert condition(None)

    schedule = TableTennisScheduleMatch.__new__(TableTennisScheduleMatch)
    schedule.wait = ImmediateWait()
    schedule._visible_from = lambda locators: (
        "You have Scheduled Match"
        if locators == schedule.SCHEDULE_CONFIRMATION_LOCATORS
        else False
    )

    schedule._wait_for_schedule_confirmation()


def test_complete_flow_returns_home_after_confirmation(monkeypatch):
    schedule = TableTennisScheduleMatch.__new__(TableTennisScheduleMatch)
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
    schedule.select_table_tennis_sport = lambda: actions.append("Table Tennis")
    schedule.select_opponent = lambda: setattr(schedule, "selected_opponent", "opponent")
    schedule.select_schedule_datetime = lambda: None
    schedule.select_venue = lambda: setattr(schedule, "selected_venue", "venue")
    schedule.select_official = lambda role: setattr(
        schedule,
        "selected_referee" if role == "Referee" else "selected_scorer",
        role,
    )
    schedule._submit_schedule_match = lambda: None
    schedule._wait_for_schedule_confirmation = lambda: actions.append("confirmation")

    schedule.complete_flow()

    assert actions.index("confirmation") < len(actions) - 1
    assert actions[0] == "home"
    assert actions[-1] == "home"
    assert actions.count("home") == 2


def test_clock_dial_taps_requested_minutes():
    unit = "minutes"
    number = 15
    expected = {"x": 558, "y": 920}
    class PickerElement:
        def __init__(self, label, rect):
            self.label = label
            self.rect = rect
            self.text = ""

        def get_attribute(self, name):
            return self.label if name == "content-desc" else None

        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

    class Driver:
        def __init__(self):
            self.seekbar = PickerElement(
                f"Select {unit} {number:02d}",
                {"x": 82, "y": 420, "width": 254, "height": 160},
            )
            self.ok = PickerElement(
                "OK",
                {"x": 542, "y": 1204, "width": 128, "height": 96},
            )
            self.gestures = []

        def find_elements(self, _strategy, selector):
            if "SeekBar" in selector:
                return [self.seekbar]
            if "OK" in selector or "Ok" in selector:
                return [self.ok]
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

    schedule = TableTennisScheduleMatch.__new__(TableTennisScheduleMatch)
    schedule.driver = Driver()
    schedule.wait = ImmediateWait()

    schedule._click_clock_number(number, unit=unit)

    assert schedule.driver.gestures == [expected]
