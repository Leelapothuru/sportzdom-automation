"""Tests for Carroms Play Now scoring and result verification."""

import pytest
from selenium.common.exceptions import TimeoutException

from pages.carroms_playnow_scoring import (
    CarromsMatchCreation,
    CarromsPlayNowScoring,
)


def test_carroms_scoring_targets_seven_three_sets():
    assert CarromsPlayNowScoring.PLAY_NOW_SET_SCORE == 7
    assert CarromsPlayNowScoring.PLAY_NOW_OPPONENT_SCORE == 3


def test_carroms_score_card_reads_both_players_and_points():
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)

    class Driver:
        page_source = (
            '<hierarchy><node content-desc="Carroms&#10;user2026.10&#10;'
            '0 - 0&#10;Set 1&#10;user2026.457"/>'
            '<node content-desc="user2026.10&#10;0 sets&#10;4&#10;'
            'user2026.457&#10;0 sets&#10;2"/></hierarchy>'
        )

    scoring.driver = Driver()

    assert scoring._live_carroms_player_scores() == {
        "user2026.10": 4,
        "user2026.457": 2,
    }


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        (
            '<hierarchy><node content-desc="Carroms&#10;user2026.10&#10;'
            '0 – 0&#10;Set 2&#10;user2026.457"/></hierarchy>',
            2,
        ),
        (
            '<hierarchy><node content-desc="SET 3&#10;Not started&#10;'
            '00:00"/></hierarchy>',
            3,
        ),
    ],
)
def test_active_carroms_set_number_is_read_from_header_or_set_card(
    source,
    expected,
):
    assert CarromsPlayNowScoring._active_carroms_set_number(source) == expected


def test_carroms_match_screens_are_not_confused_with_other_sports():
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    carrom = (
        '<hierarchy><node content-desc="Carroms&#10;user2026.10&#10;'
        '0 - 0&#10;user2026.457"/>'
        '<node content-desc="Set 1"/>'
        '<node content-desc="user2026.10 0 sets 0 user2026.457 0 sets 0"/>'
        '<node content-desc="Score Tab 2 of 6"/></hierarchy>'
    )
    tennis = carrom.replace("Carroms", "TableTennis")

    assert scoring._is_current_match_details_screen(carrom)
    assert not scoring._is_current_match_details_screen(tennis)


def test_carroms_current_match_recognizes_non_username_opponent():
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    source = (
        '<hierarchy><node content-desc="Carroms Kurnool Kings 0 – 0 Sets North Stars"/>'
        '<node content-desc="Set 1"/>'
        '<node content-desc="Kurnool Kings 0 sets 0 North Stars 0 sets 0"/>'
        '<node content-desc="Score Tab 2 of 6"/></hierarchy>'
    )

    assert scoring._is_current_match_details_screen(source)


@pytest.mark.parametrize(
    ("label", "clickable"),
    [("Start playing", "true"), ("Match settings", "false")],
)
def test_carroms_controls_tap_the_center_of_observed_bounds(
    label,
    clickable,
):
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    actions = []

    class Driver:
        page_source = (
            f'<hierarchy><node content-desc="{label}" clickable="{clickable}" '
            'enabled="true" displayed="true" bounds="[32,1438][688,1546]"/>'
            "</hierarchy>"
        )

        def find_elements(self, *_locator):
            return []

    scoring.driver = Driver()
    scoring.driver.execute_script = lambda script, arguments: actions.append(
        (script, arguments)
    )
    scoring._click_carroms_control(label)

    assert actions == [("mobile: clickGesture", {"x": 360, "y": 1492})]


def test_carroms_match_tools_use_the_labeled_touch_control():
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    labels = []
    scoring._click_carroms_control = labels.append

    scoring._open_match_tools()

    assert labels == ["Match settings"]


def test_carroms_controls_use_native_element_click_when_available():
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    clicks = []

    class Element:
        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

        def click(self):
            clicks.append("clicked")

    class Driver:
        page_source = "<hierarchy/>"

        def find_elements(self, *_locator):
            return [Element()]

    scoring.driver = Driver()
    scoring._click_carroms_control("Start playing")

    assert clicks == ["clicked"]


def test_carroms_controls_prefer_touch_over_noop_native_click():
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    actions = []

    class Element:
        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

        def click(self):
            actions.append("native click")

    class Driver:
        page_source = (
            '<hierarchy><node content-desc="Start playing" clickable="true" '
            'enabled="true" displayed="true" bounds="[32,1438][688,1546]"/>'
            "</hierarchy>"
        )

        def find_elements(self, *_locator):
            return [Element()]

        def execute_script(self, script, arguments):
            actions.append((script, arguments))

    scoring.driver = Driver()
    scoring._click_carroms_control("Start playing")

    assert actions == [
        ("mobile: clickGesture", {"x": 360, "y": 1492})
    ]


def test_carroms_start_playing_uses_native_click_if_touch_did_not_navigate(
    monkeypatch,
):
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    actions = []

    class Element:
        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

        def click(self):
            actions.append("native click")
            scoring.driver.page_source = "Carroms live score screen"

    class Driver:
        page_source = "Carroms Match Confirmation"

        def find_elements(self, *_locator):
            return [Element()]

    class ShortWait:
        def __init__(self, _driver, _timeout):
            pass

        def until(self, condition, message=""):
            if not condition(scoring.driver):
                raise TimeoutException(message)

    class ImmediateWait:
        def until(self, condition, message=""):
            if not condition(scoring.driver):
                raise TimeoutException(message)

    scoring.driver = Driver()
    scoring._is_carroms_screen = lambda source: "carroms" in source.casefold()
    scoring._is_current_match_details_screen = (
        lambda source: "live score" in source.casefold()
    )
    scoring._click_carroms_control = lambda _label: actions.append("touch gesture")
    scoring.wait = ImmediateWait()
    monkeypatch.setattr(
        "pages.carroms_playnow_scoring.WebDriverWait",
        ShortWait,
    )

    scoring.complete_toss()

    assert actions == ["touch gesture", "native click"]


def test_carroms_result_screen_uses_the_five_completed_match_tabs():
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    source = (
        '<hierarchy><node content-desc="Carroms"/>'
        '<node content-desc="Summary Tab 2 of 5"/>'
        '<node content-desc="Squads Tab 3 of 5"/></hierarchy>'
    )
    photos = (
        '<hierarchy><node content-desc="Carroms"/>'
        '<node content-desc="Photos Tab 5 of 5"/></hierarchy>'
    )
    live_score = (
        '<hierarchy><node content-desc="Carroms"/>'
        '<node content-desc="Score Tab 2 of 6"/>'
        '<node content-desc="Set 1"/></hierarchy>'
    )

    assert scoring._is_completed_results_screen(source)
    assert scoring._is_completed_results_screen(photos)
    assert not scoring._is_completed_results_screen(live_score)


def test_carroms_result_verification_visits_only_existing_result_tabs():
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    scoring.winner_name = "user2026.10"
    visited = []
    tab_text = {
        "Summary": "Set 1: 7-3; Set 2: 7-3",
        "Squads": "user2026.10",
        "Logs": "user2026.10 scored a point",
        "Photos": "upload image",
    }
    scoring._click_tab_while_scrolling_horizontally = lambda *_args: None
    scoring.verify_info_ui_and_match_data = lambda: True
    scoring.audit_visible_ui_to_end = lambda tab: visited.append(tab) or []
    scoring._audit_carroms_result_tab = lambda _locators, tab: (
        visited.append(tab),
        tab_text[tab],
    )[1]
    scoring._assert_contains_winner = lambda *_args: None
    scoring._assert_carroms_winning_score = lambda *_args: None

    scoring.verify_play_now_completed_match()

    assert visited == ["Info", "Summary", "Squads", "Logs", "Photos"]


def _mock_profile_to_my_matches_route(monkeypatch, scoring, actions):
    class Navigation:
        def __init__(self, driver):
            assert driver is scoring.driver

        def go_to_home(self):
            actions.append("Home")

        def open_profile_drawer(self):
            actions.append("Profile drawer")

    monkeypatch.setattr(
        "pages.carroms_playnow_scoring.LogoutPage",
        Navigation,
    )

    def click_first_while_scrolling(locators, message):
        assert locators == scoring.MY_MATCHES_LOCATORS
        actions.append(message)
        scoring.driver.page_source = (
            '<hierarchy><node content-desc="My Matches">'
            '<node content-desc="Upcoming"/></hierarchy>'
        )

    scoring._click_first_while_scrolling = click_first_while_scrolling
    scoring._click_first = lambda _locators, message: actions.append(message)
    scoring._click_carroms_scheduled_action = lambda: actions.append(
        "Start Playing"
    )


def _install_navigation_waits(scoring):
    class ImmediateWait:
        def until(self, condition, message=""):
            assert condition(scoring.driver), message

    scoring.wait = ImmediateWait()

    def is_visible(locator):
        source = scoring.driver.page_source.casefold()
        if locator in scoring.MY_MATCHES_LOCATORS:
            return "my matches" in source
        if locator in scoring.UPCOMING_TAB_LOCATORS:
            return "upcoming" in source
        return False

    scoring._visible = is_visible


def test_home_carroms_resume_card_routes_through_profile_and_my_matches(monkeypatch):
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    home_source = (
        '<hierarchy><node content-desc="Carroms Resume"/>'
        '<node content-desc="Live"/>'
        '<node content-desc="Upcoming"/>'
        '<node content-desc="Home | Home"/></hierarchy>'
    )

    class Driver:
        page_source = home_source

    scoring.driver = Driver()
    actions = []
    _install_navigation_waits(scoring)
    _mock_profile_to_my_matches_route(monkeypatch, scoring, actions)

    scoring.open_first_scheduled_match()

    assert actions == [
        "Home",
        "Profile drawer",
        "My Matches",
        "Upcoming tab in My Matches",
        "Start Playing",
    ]


def test_home_dialog_is_dismissed_before_opening_my_matches(monkeypatch):
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    home_source = (
        '<hierarchy><node content-desc="Live"/>'
        '<node content-desc="Upcoming"/>'
        '<node content-desc="Home | Home"/></hierarchy>'
    )
    dialog_source = (
        '<hierarchy width="720" height="1570">'
        '<android.widget.FrameLayout pane-title="Dialog">'
        '<node content-desc="Scrim" clickable="true" '
        'bounds="[0,0][720,236]"/>'
        '<node clickable="true" enabled="true" displayed="true" '
        'bounds="[640,236][720,316]"/>'
        '</android.widget.FrameLayout></hierarchy>'
    )
    actions = []

    class Driver:
        page_source = dialog_source

        def get_window_size(self):
            return {"width": 720, "height": 1570}

        def execute_script(self, script, arguments):
            actions.append(("dismiss dialog", script, arguments))
            self.page_source = home_source

    scoring.driver = Driver()
    _install_navigation_waits(scoring)
    _mock_profile_to_my_matches_route(monkeypatch, scoring, actions)

    scoring.open_first_scheduled_match()

    assert actions == [
        (
            "dismiss dialog",
            "mobile: clickGesture",
            {"x": 680, "y": 276},
        ),
        "Home",
        "Profile drawer",
        "My Matches",
        "Upcoming tab in My Matches",
        "Start Playing",
    ]


def test_player_stats_overlay_is_closed_before_opening_my_matches(monkeypatch):
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    home_source = (
        '<hierarchy><node content-desc="Live"/>'
        '<node content-desc="Upcoming"/>'
        '<node content-desc="Home | Home"/></hierarchy>'
    )
    overlay_source = (
        '<hierarchy><android.view.View pane-title=" ">'
        '<node content-desc="Dismiss" clickable="true" '
        'bounds="[0,0][720,1570]"/>'
        '<node content-desc="PLAYER STATS"/>'
        '<android.widget.Button content-desc="Close" clickable="true" '
        'enabled="true" displayed="true" bounds="[572,208][668,304]"/>'
        '</android.view.View></hierarchy>'
    )
    actions = []

    class Driver:
        page_source = overlay_source

        def get_window_size(self):
            return {"width": 720, "height": 1570}

        def execute_script(self, script, arguments):
            actions.append(("close stats overlay", script, arguments))
            self.page_source = home_source

    scoring.driver = Driver()
    _install_navigation_waits(scoring)
    _mock_profile_to_my_matches_route(monkeypatch, scoring, actions)

    scoring.open_first_scheduled_match()

    assert actions == [
        (
            "close stats overlay",
            "mobile: clickGesture",
            {"x": 620, "y": 256},
        ),
        "Home",
        "Profile drawer",
        "My Matches",
        "Upcoming tab in My Matches",
        "Start Playing",
    ]


def test_carroms_score_verification_requires_two_seven_three_sets():
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    scoring.winner_name = "user2026.10"

    scoring._assert_carroms_winning_score(
        "Summary",
        "Set 1: 7-3; Set 2: 7-3",
    )
    scoring._assert_carroms_winning_score(
        "Summary",
        "SET BY SET user2026.10 7 7 user2026.457 3 3",
    )
    scoring._assert_carroms_winning_score(
        "Summary",
        "SET BY SET Kurnool Kings 7 7 North Stars 3 3",
    )

    with pytest.raises(AssertionError, match="7-3"):
        scoring._assert_carroms_winning_score(
            "Summary",
            "Set 1: 7-4; Set 2: 7-4",
        )


@pytest.mark.parametrize(
    ("undo", "initial_score", "expected_score"),
    [(False, 0, 1), (True, 1, 0)],
)
def test_carroms_waits_for_each_point_to_update_the_live_score(
    undo,
    initial_score,
    expected_score,
):
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    scores = {"user2026.10": initial_score, "user2026.457": 0}
    scoring.driver = type("Driver", (), {"page_source": "<hierarchy/>"})()
    scoring._live_carroms_player_scores = lambda: dict(scores)
    scoring._active_set_score_map = lambda _source: dict(scores)
    scoring._click_point_for_player = lambda username, *, undo=False: scores.__setitem__(
        username.casefold(),
        scores[username.casefold()] + (-1 if undo else 1),
    )

    class ImmediateWait:
        calls = 0

        def until(self, condition, message=""):
            self.calls += 1
            result = condition(scoring.driver)
            assert result, message
            return result

    scoring.wait = ImmediateWait()

    scoring._click_carroms_point_and_wait_for_score_change(
        "user2026.10",
        undo=undo,
    )

    assert scores["user2026.10"] == expected_score
    assert scoring.wait.calls == 1


def test_carroms_set_scoring_uses_point_controls_without_pro_mode():
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="Carroms&#10;user2026.10&#10;'
                '0 – 0&#10;Set 1&#10;user2026.457"/>'
                '<node content-desc="user2026.10&#10;0 sets&#10;5&#10;'
                'user2026.457&#10;0 sets&#10;2"/></hierarchy>'
            )
        },
    )()
    points = []
    scores = {"user2026.10": 5, "user2026.457": 2}
    scoring._start_unstarted_carroms_set_if_needed = lambda: None
    scoring._live_carroms_player_scores = lambda: dict(scores)

    def click_point(username, *, undo=False):
        points.append(username)
        key = username.casefold()
        scores[key] += -1 if undo else 1

    scoring._click_carroms_point_and_wait_for_score_change = (
        click_point
    )
    scoring._end_set = lambda *_players: points.append("end set")

    scoring._score_one_carroms_set("user2026.10", "user2026.457")

    assert points == [
        "user2026.457",
        "user2026.10",
        "user2026.10",
        "end set",
    ]


def test_carroms_set_two_uses_pro_points_for_both_players_before_quick_points():
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="Carroms Set 2"/>'
                "</hierarchy>"
            )
        },
    )()
    actions = []
    scoring._start_unstarted_carroms_set_if_needed = lambda: None
    scores = {"user2026.10": 0, "user2026.457": 0}
    scoring._live_carroms_player_scores = lambda: dict(scores)
    scoring._active_carroms_set_number = lambda _source: 2
    scoring._selected_carroms_set_is_finished = lambda *_args: False

    def score_pro_points(self_user, opponent):
        actions.append(("Pro special points", self_user, opponent))
        scores[self_user] = 2
        scores[opponent] = 2
        return True

    scoring._score_set_two_pro_points = score_pro_points
    def click_point(username, *, undo=False):
        actions.append(username)
        scores[username.casefold()] += -1 if undo else 1

    scoring._click_carroms_point_and_wait_for_score_change = click_point
    scoring._end_set = lambda *players: actions.append(("end set", *players))

    scoring._score_one_carroms_set(
        "user2026.10",
        "user2026.457",
        use_pro_points=True,
    )

    assert actions == [
        ("Pro special points", "user2026.10", "user2026.457"),
        *(["user2026.457"] * 1),
        *(["user2026.10"] * 5),
        ("end set", "user2026.10", "user2026.457"),
    ]


def test_carroms_rechecks_live_scores_after_pro_before_quick_points():
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    scoring.driver = type("Driver", (), {"page_source": "Carroms Set 2"})()
    scores = {"user2026.10": 0, "user2026.457": 0}
    actions = []
    scoring._start_unstarted_carroms_set_if_needed = lambda: None
    scoring._live_carroms_player_scores = lambda: dict(scores)
    scoring._active_carroms_set_number = lambda _source: 2
    scoring._selected_carroms_set_is_finished = lambda *_args: False

    def score_pro_points(self_user, opponent):
        scores[self_user] = 2
        scores[opponent] = 2
        return True

    scoring._score_set_two_pro_points = score_pro_points
    def click_point(username, *, undo=False):
        actions.append(username)
        scores[username.casefold()] += -1 if undo else 1

    scoring._click_carroms_point_and_wait_for_score_change = click_point
    scoring._end_set = lambda *_players: actions.append("end set")

    scoring._score_one_carroms_set(
        "user2026.10",
        "user2026.457",
        use_pro_points=True,
    )

    assert actions == [
        "user2026.457",
        *(["user2026.10"] * 5),
        "end set",
    ]


def test_carroms_undoes_excess_pro_points_before_finishing_the_set():
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    scoring.driver = type("Driver", (), {"page_source": "Carroms Set 2"})()
    scores = {"user2026.10": 0, "user2026.457": 0}
    actions = []
    scoring._start_unstarted_carroms_set_if_needed = lambda: None
    scoring._live_carroms_player_scores = lambda: dict(scores)
    scoring._active_carroms_set_number = lambda _source: 2
    scoring._selected_carroms_set_is_finished = lambda *_args: False

    def score_pro(self_user, opponent):
        scores[self_user] = 8
        scores[opponent] = 4
        return True

    def click_point(username, *, undo=False):
        actions.append(("undo" if undo else "point", username))
        scores[username.casefold()] += -1 if undo else 1

    scoring._score_set_two_pro_points = score_pro
    scoring._click_carroms_point_and_wait_for_score_change = click_point
    scoring._end_set = lambda *_players: actions.append("end set")

    scoring._score_one_carroms_set(
        "user2026.10",
        "user2026.457",
        use_pro_points=True,
    )

    assert actions == [
        ("undo", "user2026.457"),
        ("undo", "user2026.10"),
        "end set",
    ]


def test_carroms_uses_all_quick_points_when_pro_is_unavailable():
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    scoring.driver = type("Driver", (), {"page_source": "Carroms Set 2"})()
    actions = []
    scores = {"user2026.10": 0, "user2026.457": 0}
    scoring._start_unstarted_carroms_set_if_needed = lambda: None
    scoring._live_carroms_player_scores = lambda: dict(scores)
    scoring._active_carroms_set_number = lambda _source: 2
    scoring._selected_carroms_set_is_finished = lambda *_args: False
    scoring._score_set_two_pro_points = lambda *_players: False

    def click_point(username, *, undo=False):
        actions.append(username)
        scores[username.casefold()] += -1 if undo else 1

    scoring._click_carroms_point_and_wait_for_score_change = click_point
    scoring._end_set = lambda *_players: actions.append("end set")

    scoring._score_one_carroms_set(
        "user2026.10",
        "user2026.457",
        use_pro_points=True,
    )

    assert actions == ["user2026.457"] * 3 + ["user2026.10"] * 7 + ["end set"]


def test_carroms_set_scoring_undoes_points_above_the_target():
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="Carroms&#10;user2026.10&#10;'
                '0 – 0&#10;Set 1&#10;user2026.457"/>'
                '<node content-desc="user2026.10&#10;0 sets&#10;8&#10;'
                'user2026.457&#10;0 sets&#10;4"/></hierarchy>'
            )
        },
    )()
    scores = {"user2026.10": 8, "user2026.457": 4}
    actions = []
    scoring._start_unstarted_carroms_set_if_needed = lambda: None
    scoring._live_carroms_player_scores = lambda: dict(scores)

    def click_point(username, *, undo=False):
        actions.append(("undo" if undo else "point", username))
        scores[username.casefold()] += -1 if undo else 1

    scoring._click_carroms_point_and_wait_for_score_change = click_point
    scoring._end_set = lambda *_players: actions.append("end set")

    scoring._score_one_carroms_set("user2026.10", "user2026.457")

    assert actions == [
        ("undo", "user2026.457"),
        ("undo", "user2026.10"),
        "end set",
    ]


def test_carroms_match_resume_on_set_two_does_not_score_set_one_again():
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="Carroms&#10;user2026.10&#10;'
                '1 – 0&#10;Set 2&#10;user2026.457"/></hierarchy>'
            )
        },
    )()
    scoring.winner_name = None
    scoring.player_names = set()
    actions = []
    scoring._score_one_carroms_set = lambda *players, **kwargs: actions.append(
        ("score", *players)
    )
    scoring._finish_match = lambda: actions.append("finish")

    scoring.score_play_now_match("user2026.10", "user2026.457")

    assert actions == [
        ("score", "user2026.10", "user2026.457"),
        "finish",
    ]


def test_carroms_scheduled_action_waits_for_match_confirmation_screen():
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy bounds="[0,0][720,1570]">'
                '<node content-desc="FRIENDLY MATCH Carroms" '
                'bounds="[0,100][720,900]">'
                '<node content-desc="Start Playing" clickable="true" '
                'enabled="true" displayed="true" '
                'bounds="[32,500][688,600]"/></node></hierarchy>'
            ),
            "get_window_size": lambda _self: {"width": 720, "height": 1570},
            "execute_script": lambda self, _script, _arguments: setattr(
                self,
                "page_source",
                '<hierarchy><node content-desc="Carroms"/>'
                '<node content-desc="Match Confirmation"/></hierarchy>',
            ),
        },
    )()

    class Wait:
        def until(self, condition, message=""):
            assert condition(None), message

    scoring.wait = Wait()

    scoring._click_carroms_scheduled_action(max_swipes=0)

    assert scoring._is_carroms_match_context(scoring.driver.page_source)


def test_carroms_flow_skips_scorer_setup_when_confirmation_already_assigns_user():
    scoring = CarromsPlayNowScoring.__new__(CarromsPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="Carroms Match Confirmation '
                'Ready for the toss Officials user.self Scorer You">'
                "</node></hierarchy>"
            )
        },
    )()
    scoring.winner_name = None
    scoring.player_names = set()
    actions = []

    scoring._is_completed_results_screen = lambda _source: False
    scoring._is_carroms_match_context = lambda _source: True

    def fail_if_scorer_setup_is_requested():
        pytest.fail("The current user is already assigned as scorer")

    def start_playing():
        actions.append("start playing")
        scoring.driver.page_source = "Carroms score screen"

    scoring.confirm_scorer = fail_if_scorer_setup_is_requested
    scoring.complete_toss = start_playing
    scoring._remember_match_people = lambda: None
    scoring._click_first_while_scrolling = lambda *_args: None
    scoring._live_carroms_player_scores = lambda: {
        "user.self": 0,
        "user.opponent": 0,
    }
    scoring.score_play_now_match = lambda *players: actions.append(
        ("score", *players)
    )

    scoring.complete_match_scoring_flow()

    assert actions == [
        "start playing",
        ("score", "user.self", "user.opponent"),
    ]


def test_carroms_match_creation_scrolls_picker_before_selecting_sport():
    creation = CarromsMatchCreation.__new__(CarromsMatchCreation)
    clicks = []
    swipes = []

    class Driver:
        sources = iter(
            (
                '<hierarchy bounds="[0,0][720,1570]">'
                '<node content-desc="Carroms" clickable="true" '
                'bounds="[32,1440][240,1570]"/></hierarchy>',
                '<hierarchy bounds="[0,0][720,1570]">'
                '<node content-desc="Carroms" clickable="true" '
                'bounds="[32,618][240,847]"/></hierarchy>',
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

    creation.driver = Driver()
    creation.wait = Wait()
    creation._has_visible_element = lambda _locator: True
    creation.CURRENT_START_MATCH = (("test", "start"),)

    creation.select_carroms_sport()

    assert len(swipes) == 1
    assert clicks == [
        ("mobile: clickGesture", {"x": 136, "y": 732})
    ]


def test_carroms_match_creation_refuses_to_select_when_sport_is_missing():
    creation = CarromsMatchCreation.__new__(CarromsMatchCreation)

    class Driver:
        page_source = '<hierarchy><node content-desc="Badminton"/></hierarchy>'

        def get_window_size(self):
            return {"width": 720, "height": 1570}

        def swipe(self, *_args):
            pass

    creation.driver = Driver()
    creation.wait = object()

    with pytest.raises(TimeoutException, match="refusing to select another sport"):
        creation.select_carroms_sport()
