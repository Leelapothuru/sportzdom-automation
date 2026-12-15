"""Integration test for scheduled set-match scoring."""

import pytest
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException

from pages.badminton_playnow_scoring import BadmintonPlayNowScoring
from pages.badminton_playnow_match_acceptance import (
    Account,
    BadmintonPlayNowMatchAcceptance,
)
from pages.ball_badminton_playnow_scoring import BallBadmintonPlayNowScoring
from pages.carroms_playnow_scoring import CarromsPlayNowScoring
from pages.kho_kho_playnow_scoring import KhoKhoPlayNowScoring
from pages.pickleball_playnow_scoring import PickleballPlayNowScoring
from pages.sepak_takraw_playnow_scoring import SepakTakrawPlayNowScoring
from pages.squash_playnow_scoring import SquashPlayNowScoring
from pages.table_tennis_playnow_scoring import TableTennisPlayNowScoring
from pages.throwball_playnow_scoring import ThrowballPlayNowScoring
from pages.volleyball_playnow_scoring import VolleyballPlayNowScoring


@pytest.mark.parametrize(
    "scoring_class",
    [
        BadmintonPlayNowScoring,
        BallBadmintonPlayNowScoring,
        CarromsPlayNowScoring,
        KhoKhoPlayNowScoring,
        PickleballPlayNowScoring,
        SepakTakrawPlayNowScoring,
        SquashPlayNowScoring,
        TableTennisPlayNowScoring,
        ThrowballPlayNowScoring,
        VolleyballPlayNowScoring,
    ],
)
def test_set_based_sports_use_seven_three_scoring_targets(scoring_class):
    assert (
        scoring_class.PLAY_NOW_SET_SCORE,
        scoring_class.PLAY_NOW_OPPONENT_SCORE,
    ) == (7, 3)


@pytest.mark.parametrize(
    "scoring_class",
    [
        BadmintonPlayNowScoring,
        VolleyballPlayNowScoring,
        ThrowballPlayNowScoring,
        SepakTakrawPlayNowScoring,
    ],
)
def test_set_side_parsers_accept_team_names_without_user_prefix(scoring_class):
    source = (
        '<hierarchy><node content-desc="Kurnool Kings 0 sets 0 '
        'North Stars 0 sets 0"/></hierarchy>'
    )

    assert scoring_class._active_set_scores(source) == (
        "Kurnool Kings",
        0,
        "North Stars",
        0,
    )


def test_legacy_set_scoring_uses_seven_three_before_reset():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    actions = []
    scoring._click_times = lambda locator, count: actions.append((locator, count))
    scoring._click = lambda locator: actions.append((locator, 1))

    scoring.score_winning_set()

    assert actions == [
        (scoring.ADD_SELF_POINT, 3),
        (scoring.REMOVE_SELF_POINT, 1),
        (scoring.ADD_OPPONENT_POINT, 3),
        (scoring.ADD_SELF_POINT, 5),
        (scoring.RESET_SET, 1),
    ]


def test_scoring_navigates_from_home_to_my_matches_upcoming():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type("Driver", (), {"page_source": "Home screen"})()
    clicks = []
    scoring._visible = lambda _locator: False
    scoring._click_first = lambda _locators, description: clicks.append(description)
    scoring._click_go_for_toss = lambda: clicks.append("Go For Toss")

    scoring.open_first_scheduled_match()

    assert clicks == [
        "Profile icon",
        "My Matches",
        "Upcoming tab in My Matches",
        "Go For Toss",
    ]


def test_scoring_uses_upcoming_when_already_on_my_matches():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type("Driver", (), {"page_source": "My Matches Scheduled"})()
    clicks = []
    scoring._visible = lambda locator: locator in scoring.UPCOMING_TAB_LOCATORS
    scoring._click_first = lambda _locators, description: clicks.append(description)
    scoring._click_go_for_toss = lambda: clicks.append("Go For Toss")

    scoring.open_first_scheduled_match()

    assert clicks == [
        "Upcoming tab in My Matches",
        "Go For Toss",
    ]


def test_scoring_falls_back_to_proposed_when_upcoming_has_no_go_for_toss():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type("Driver", (), {"page_source": "My Matches Scheduled"})()
    clicks = []
    scoring._visible = lambda locator: locator in scoring.UPCOMING_TAB_LOCATORS
    scoring._click_first = lambda _locators, description: clicks.append(description)
    start_attempts = iter((False, True))

    def click_go_for_toss():
        clicks.append("Go For Toss")
        if not next(start_attempts):
            raise TimeoutException("No Go For Toss button on Upcoming")

    scoring._click_go_for_toss = click_go_for_toss

    scoring.open_first_scheduled_match()

    assert clicks == [
        "Upcoming tab in My Matches",
        "Go For Toss",
        "Proposed tab in My Matches",
        "Go For Toss",
    ]


def test_go_for_toss_scrolls_down_until_the_first_button_is_visible():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    actions = []

    class GoForTossButton:
        def is_displayed(self):
            return actions.count("scroll down") >= 2

        def is_enabled(self):
            return True

        def click(self):
            actions.append("Go For Toss")

    class Driver:
        def find_elements(self, _by, _selector):
            return [GoForTossButton()]

        def get_window_size(self):
            return {"width": 720, "height": 1500}

        def swipe(self, _x, start_y, _x2, end_y, _duration):
            assert start_y > end_y
            actions.append("scroll down")

    scoring.driver = Driver()

    scoring._click_go_for_toss()

    assert actions == ["scroll down", "scroll down", "Go For Toss"]


def test_scoring_stays_on_current_match_confirmation():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type("Driver", (), {"page_source": "Match Confirmation"})()
    clicks = []
    scoring._click_first = lambda _locators, description: clicks.append(description)

    scoring.open_first_scheduled_match()

    assert clicks == []


def test_confirm_scorer_skips_already_assigned_current_scorer():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                "Match Confirmation Scorer assigned. "
                "The scorer starts the match and records the score."
            )
        },
    )()
    remembered = []
    scoring._visible = lambda _locator: False
    scoring._remember_match_people = lambda: remembered.append(True)
    scoring._click = lambda _locator: (_ for _ in ()).throw(
        AssertionError("Already assigned scorer should not be changed")
    )

    scoring.confirm_scorer()

    assert remembered == [True]


def test_confirm_scorer_skips_refresh_when_go_for_toss_is_ready():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {"page_source": "Match Confirmation Ready for the toss"},
    )()
    remembered = []
    scoring._visible = lambda locator: locator in scoring.GO_FOR_TOSS_LOCATORS
    scoring._remember_match_people = lambda: remembered.append(True)
    scoring._click = lambda _locator: (_ for _ in ()).throw(
        AssertionError("Ready confirmation should not refresh")
    )

    scoring.confirm_scorer()

    assert remembered == [True]


def test_open_live_scoring_selects_score_tab_in_current_ui():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    actions = []
    scoring._visible = lambda locator: locator in scoring.SCORE_TAB_LOCATORS
    def click_first(_locators, description):
        actions.append(description)
        if description == "Confirm End set":
            driver.page_source = "Set 1 Finished"

    class ImmediateWait:
        def until(self, condition):
            assert condition(driver)

    scoring.wait = ImmediateWait()
    scoring._click_first = click_first
    scoring._click = lambda locator: actions.append(locator)

    scoring.open_live_scoring()

    assert actions == ["Score tab"]


def test_point_scoring_clicks_player_point_button():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    clicks = []

    class Driver:
        def get_window_size(self):
            return {"width": 720, "height": 1570}

        @property
        def page_source(self):
            return (
                '<hierarchy><node content-desc="user.self" '
                'bounds="[0,100][100,150]" displayed="true" enabled="true"/>'
                '<node content-desc="Point" bounds="[0,200][100,250]" '
                'displayed="true" enabled="true"/></hierarchy>'
            )

        def execute_script(self, script, arguments):
            clicks.append((script, arguments))

    scoring.driver = Driver()

    scoring._click_point_for_player("user.self")

    assert clicks == [("mobile: clickGesture", {"x": 50, "y": 225})]


def test_point_scoring_selects_the_named_player_in_a_merged_card():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    clicks = []

    class Driver:
        def get_window_size(self):
            return {"width": 720, "height": 1570}

        @property
        def page_source(self):
            return (
                '<hierarchy><node content-desc="user.self&#10;0 sets&#10;0&#10;'
                'user.opponent&#10;0 sets&#10;0" bounds="[0,100][300,500]" '
                'displayed="true" enabled="true"/>'
                '<node content-desc="Point" bounds="[0,200][100,250]" '
                'displayed="true" enabled="true"/>'
                '<node content-desc="Point" bounds="[0,400][100,450]" '
                'displayed="true" enabled="true"/></hierarchy>'
            )

        def execute_script(self, script, arguments):
            clicks.append((script, arguments))

    scoring.driver = Driver()

    scoring._click_point_for_player("user.opponent")

    assert clicks == [("mobile: clickGesture", {"x": 50, "y": 425})]


@pytest.mark.parametrize(
    ("undo", "initial_score", "expected_score"),
    [(False, 3, 4), (True, 4, 3)],
)
def test_point_action_waits_for_the_live_score_to_change(
    monkeypatch,
    undo,
    initial_score,
    expected_score,
):
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.timeout = 1
    scores = {"user.self": initial_score, "user.opponent": 3}
    actions = []

    def update_score_source():
        scoring.driver.page_source = (
            '<hierarchy><node content-desc="user.self&#10;0 sets&#10;'
            f'{scores["user.self"]}&#10;user.opponent&#10;0 sets&#10;'
            f'{scores["user.opponent"]}"/></hierarchy>'
        )

    class ImmediateWait:
        def __init__(self, _driver, _timeout):
            pass

        def until(self, condition, message=""):
            result = condition(scoring.driver)
            if not result:
                raise TimeoutException(message)
            return result

    scoring.driver = type("Driver", (), {"page_source": ""})()
    update_score_source()

    def click_point(username, *, side_index, undo):
        actions.append((username, side_index, undo))
        scores[username.casefold()] += -1 if undo else 1
        update_score_source()

    scoring._click_point_for_player = click_point
    monkeypatch.setattr(
        "pages.badminton_playnow_scoring.WebDriverWait",
        ImmediateWait,
    )

    scoring._click_point_and_wait_for_score_change(
        "user.self",
        "user.self",
        "user.opponent",
        side_index=0,
        undo=undo,
    )

    assert scores["user.self"] == expected_score
    assert actions == [("user.self", 0, undo)]


@pytest.mark.parametrize(
    ("side_index", "expected_y"),
    [(0, 225), (1, 425)],
)
def test_point_scoring_uses_side_order_when_display_names_differ(
    side_index,
    expected_y,
):
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    clicks = []

    class Driver:
        def get_window_size(self):
            return {"width": 720, "height": 1570}

        @property
        def page_source(self):
            return (
                '<hierarchy><node content-desc="K&#10;kittu&#10;0 sets&#10;0&#10;'
                'B&#10;Badminton_FB05&#10;0 sets&#10;0" '
                'bounds="[0,100][300,500]" displayed="true" enabled="true"/>'
                '<node content-desc="Point" bounds="[0,200][100,250]" '
                'displayed="true" enabled="true"/>'
                '<node content-desc="Point" bounds="[0,400][100,450]" '
                'displayed="true" enabled="true"/></hierarchy>'
            )

        def execute_script(self, script, arguments):
            clicks.append((script, arguments))

    scoring.driver = Driver()

    scoring._click_point_for_player(
        "unmatched-username",
        side_index=side_index,
    )

    assert clicks == [
        ("mobile: clickGesture", {"x": 50, "y": expected_y}),
    ]


def test_point_scoring_matches_team_name_split_across_accessibility_lines():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    clicks = []

    class Driver:
        def get_window_size(self):
            return {"width": 720, "height": 1570}

        @property
        def page_source(self):
            return (
                '<hierarchy><node content-desc="K&#10;kittu&#10;0 sets&#10;0&#10;'
                'R&#10;Rishi 2026.1 Badminton Team&#10;0 sets&#10;0" '
                'bounds="[28,1224][692,1570]" displayed="true" enabled="true"/>'
                '<node content-desc="Point" bounds="[55,1473][665,1570]" '
                'displayed="true" enabled="true"/></hierarchy>'
            )

        def execute_script(self, script, arguments):
            clicks.append((script, arguments))

    scoring.driver = Driver()

    scoring._click_point_for_player("K kittu")

    assert clicks == [
        ("mobile: clickGesture", {"x": 360, "y": 1521}),
    ]


def test_point_scoring_selects_second_player_when_only_their_point_is_visible():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    clicks = []

    class Driver:
        def get_window_size(self):
            return {"width": 720, "height": 1570}

        @property
        def page_source(self):
            return (
                '<hierarchy><node content-desc="user.self&#10;1 set&#10;4&#10;'
                'Sharath208&#10;0 sets&#10;0" bounds="[28,506][692,1134]" '
                'displayed="true" enabled="true">'
                '<node content-desc="Undo point" bounds="[55,516][665,592]" '
                'displayed="true" enabled="true"/>'
                '<node content-desc="Point" bounds="[55,887][665,1015]" '
                'displayed="true" enabled="true"/>'
                '<node content-desc="Undo point" bounds="[55,1031][665,1107]" '
                'displayed="true" enabled="false"/>'
                "</node></hierarchy>"
            )

        def execute_script(self, script, arguments):
            clicks.append((script, arguments))

    scoring.driver = Driver()

    scoring._click_point_for_player("Sharath208")

    assert clicks == [
        ("mobile: clickGesture", {"x": 360, "y": 951}),
    ]


def test_point_scoring_scrolls_toward_top_for_first_player():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    clicks = []

    class Driver:
        def __init__(self):
            self.top_control_visible = False
            self.swipes = []

        def get_window_size(self):
            return {"width": 720, "height": 1570}

        @property
        def page_source(self):
            if self.top_control_visible:
                first_point = (
                    '<android.widget.Button content-desc="Point" '
                    'bounds="[55,887][665,1015]" displayed="true" enabled="true"/>'
                )
                undo_bounds = (
                    '<android.widget.Button content-desc="Undo point" '
                    'bounds="[55,1031][665,1107]" displayed="true" enabled="true"/>'
                    '<android.widget.Button content-desc="Undo point" '
                    'bounds="[55,1400][665,1476]" displayed="true" enabled="false"/>'
                )
            else:
                first_point = ""
                undo_bounds = (
                    '<android.widget.Button content-desc="Undo point" '
                    'bounds="[55,516][665,592]" displayed="true" enabled="true"/>'
                    '<android.widget.Button content-desc="Undo point" '
                    'bounds="[55,1031][665,1107]" displayed="true" enabled="true"/>'
                )
            second_point = (
                '<android.widget.Button content-desc="Point" '
                'bounds="[55,887][665,1015]" displayed="true" enabled="true"/>'
                if not self.top_control_visible
                else ""
            )
            return (
                '<hierarchy><android.widget.ScrollView '
                'class="android.widget.ScrollView" bounds="[0,506][720,1570]" '
                'displayed="true"><android.view.View '
                'content-desc="user.self&#10;1 set&#10;4&#10;Sharath208&#10;'
                '0 sets&#10;1" bounds="[28,506][692,1134]" displayed="true">'
                f"{undo_bounds}{first_point}{second_point}"
                "</android.view.View></android.widget.ScrollView></hierarchy>"
            )

        def swipe(self, start_x, start_y, end_x, end_y, duration):
            self.swipes.append((start_x, start_y, end_x, end_y, duration))
            if end_y > start_y:
                self.top_control_visible = True

        def execute_script(self, script, arguments):
            clicks.append((script, arguments))

    scoring.driver = Driver()

    scoring._click_point_for_player("user.self")

    first_swipe = scoring.driver.swipes[0]
    assert first_swipe[3] > first_swipe[1]
    assert clicks == [
        ("mobile: clickGesture", {"x": 360, "y": 951}),
    ]


def test_point_scoring_scrolls_clipped_second_player_control_into_view():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    clicks = []

    class Driver:
        def __init__(self):
            self.scrolled = False
            self.swipes = []

        def get_window_size(self):
            return {"width": 720, "height": 1570}

        @property
        def page_source(self):
            if self.scrolled:
                controls = (
                    '<android.widget.Button content-desc="Point" '
                    'bounds="[55,1026][665,1154]" displayed="true" enabled="true"/>'
                    '<android.widget.Button content-desc="Undo point" '
                    'bounds="[55,1170][665,1246]" displayed="true" enabled="true"/>'
                    '<android.widget.Button content-desc="Point" '
                    'bounds="[55,1350][665,1478]" displayed="true" enabled="true"/>'
                    '<android.widget.Button content-desc="Undo point" '
                    'bounds="[55,1494][665,1570]" displayed="true" enabled="true"/>'
                )
            else:
                controls = (
                    '<android.widget.Button content-desc="Undo point" '
                    'bounds="[55,1170][665,1246]" displayed="true" enabled="true"/>'
                    '<android.widget.Button content-desc="Point" '
                    'bounds="[55,1026][665,1154]" displayed="true" enabled="true"/>'
                    '<android.widget.Button content-desc="Point" '
                    'bounds="[55,1541][665,1570]" displayed="true" enabled="true"/>'
                )
            return (
                '<hierarchy><android.widget.ScrollView '
                'class="android.widget.ScrollView" bounds="[0,506][720,1570]" '
                'displayed="true"><android.view.View '
                'content-desc="K kittu&#10;1 set&#10;6&#10;'
                'Badminton_FB05&#10;0 sets&#10;2" '
                'bounds="[28,506][692,1570]" displayed="true">'
                f"{controls}"
                "</android.view.View></android.widget.ScrollView></hierarchy>"
            )

        def swipe(self, start_x, start_y, end_x, end_y, duration):
            self.swipes.append((start_x, start_y, end_x, end_y, duration))
            if start_y > end_y:
                self.scrolled = True

        def execute_script(self, script, arguments):
            clicks.append((script, arguments))

    scoring.driver = Driver()

    scoring._click_point_for_player("unmatched-username", side_index=1)

    assert scoring.driver.swipes[0][1] > scoring.driver.swipes[0][3]
    assert clicks == [
        ("mobile: clickGesture", {"x": 360, "y": 1414}),
    ]


def test_undo_point_scrolls_to_and_selects_the_correct_side_control():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    clicks = []

    class Driver:
        def __init__(self):
            self.scrolled = False
            self.swipes = []

        def get_window_size(self):
            return {"width": 720, "height": 1570}

        @property
        def page_source(self):
            undo_controls = (
                '<android.widget.Button content-desc="Undo point" '
                'bounds="[55,650][665,726]" displayed="true" enabled="true"/>'
                '<android.widget.Button content-desc="Undo point" '
                'bounds="[55,1250][665,1326]" displayed="true" enabled="true"/>'
                if self.scrolled
                else ""
            )
            return (
                '<hierarchy><android.widget.ScrollView '
                'class="android.widget.ScrollView" bounds="[0,506][720,1570]" '
                'displayed="true"><android.view.View '
                'content-desc="team-a 0 sets 8 team-b 0 sets 3" '
                'bounds="[28,506][692,1570]" displayed="true">'
                f"{undo_controls}"
                "</android.view.View></android.widget.ScrollView></hierarchy>"
            )

        def swipe(self, start_x, start_y, end_x, end_y, duration):
            self.swipes.append((start_x, start_y, end_x, end_y, duration))
            if start_y > end_y:
                self.scrolled = True

        def execute_script(self, script, arguments):
            clicks.append((script, arguments))

    scoring.driver = Driver()

    scoring._click_point_for_player("team-a", side_index=0, undo=True)

    assert scoring.driver.swipes[0][1] > scoring.driver.swipes[0][3]
    assert clicks == [
        ("mobile: clickGesture", {"x": 360, "y": 688}),
    ]


@pytest.mark.parametrize(
    ("username", "expected_y"),
    [("user.self", 225), ("user.opponent", 425)],
)
def test_point_scoring_ignores_first_to_sets_summary_card(username, expected_y):
    clicks = []

    class Driver:
        @property
        def page_source(self):
            return (
                '<hierarchy><node content-desc="user.self&#10;0 sets&#10;0&#10;'
                'user.opponent&#10;0 sets&#10;0" bounds="[0,100][300,500]" '
                'displayed="true"/>'
                '<node content-desc="Point" bounds="[0,200][100,250]" '
                'displayed="true" enabled="true"/>'
                '<node content-desc="Point" bounds="[0,400][100,450]" '
                'displayed="true" enabled="true"/>'
                '<node content-desc="First to 2 sets wins&#10;user.self&#10;'
                'Sharath208" bounds="[0,500][300,550]" displayed="true"/>'
                "</hierarchy>"
            )

        def get_window_size(self):
            return {"width": 720, "height": 1570}

        def execute_script(self, script, arguments):
            clicks.append((script, arguments))

    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = Driver()

    scoring._click_point_for_player(username)

    assert clicks == [
        ("mobile: clickGesture", {"x": 50, "y": expected_y}),
    ]


def test_toss_winner_selects_scorer_player_card_when_self_opponent_labels_are_missing():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.winner_name = "user.self"
    clicked = []

    class PlayerCard:
        text = "user.self"
        rect = {"y": 500}

        def get_attribute(self, _name):
            return ""

        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

        def click(self):
            clicked.append(self.text)

    class Driver:
        def find_elements(self, _by, _selector):
            return [PlayerCard()]

    scoring.driver = Driver()
    scoring._visible = lambda _locator: False

    scoring._select_toss_winner()

    assert clicked == ["user.self"]


def test_toss_winner_selects_first_side_when_doubles_labels_are_team_names():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.winner_name = "user.self"
    scoring.is_doubles = True
    clicked = []

    class TeamCard:
        text = ""

        def __init__(self, label, x):
            self.label = label
            self.rect = {"x": x}

        def get_attribute(self, _name):
            return self.label

        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

        def click(self):
            clicked.append(self.label)

    left_card = TeamCard("K\nkittu", 52)
    right_card = TeamCard("RT\nRishi 2026.1 Badminton Team", 365)

    class Driver:
        page_source = '<node content-desc="Who won the toss?"/>'

        def find_elements(self, _by, _selector):
            return [right_card, left_card]

    scoring.driver = Driver()
    scoring._visible = lambda _locator: False
    scoring._remember_match_people = lambda: None

    scoring._select_toss_winner()

    assert clicked == ["K\nkittu"]
    assert scoring._scorer_side_index == 0


@pytest.mark.parametrize("card_count", [1, 3])
def test_toss_winner_does_not_guess_when_side_cards_are_ambiguous(card_count):
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.winner_name = "user.self"
    scoring.is_doubles = True

    class TeamCard:
        text = ""

        def __init__(self, index):
            self.label = f"Team {index}"
            self.rect = {"x": index * 100}

        def get_attribute(self, _name):
            return self.label

        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

    cards = [TeamCard(index) for index in range(card_count)]

    class Driver:
        page_source = '<node content-desc="Who won the toss?"/>'

        def find_elements(self, _by, _selector):
            return cards

    scoring.driver = Driver()
    scoring._visible = lambda _locator: False
    scoring._remember_match_people = lambda: None

    with pytest.raises(
        TimeoutException,
        match="did not expose the scorer's player card",
    ):
        scoring._select_toss_winner()


def test_complete_toss_scrolls_for_choice_and_start_playing_on_legacy_screen():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    class Driver:
        page_source = "Toss"

    scoring.driver = Driver()
    actions = []

    class StartPlayingButton:
        def is_enabled(self):
            return True

        def is_displayed(self):
            return actions.count("scroll down") >= 2

        def click(self):
            actions.append("Start Playing control on completed toss")
            scoring.driver.page_source = "Score\nTab 1 of 7"

    start_playing_button = StartPlayingButton()
    scoring.driver.find_elements = lambda *_locator: [start_playing_button]
    scoring.driver.get_window_size = lambda: {"width": 720, "height": 1500}

    def swipe(_x, start_y, _x2, end_y, _duration):
        assert start_y > end_y
        actions.append("scroll down")

    scoring.driver.swipe = swipe

    def is_visible(locator):
        return "Score\nTab 1 of 7" in scoring.driver.page_source and (
            locator in scoring.SCORE_TAB_LOCATORS
        )

    class ImmediateWait:
        def until(self, condition, message=""):
            result = condition(scoring.driver)
            assert result, message
            return result

    scoring._visible = is_visible
    scoring.wait = ImmediateWait()
    def click(_locator):
        actions.append("Flip Coin")
        scoring.driver.page_source = "Toss\nCoin flipped. What did you choose?"

    scoring._click = click
    scoring._select_toss_winner = lambda: actions.append("Toss winner")
    scoring._select_toss_preference = lambda: actions.append(
        "Serve or court preference selected"
    )

    def click_while_scrolling(_locators, description):
        actions.append(description)

    scoring._click_first_while_scrolling = click_while_scrolling
    scoring.complete_toss()

    assert actions == [
        "Flip Coin",
        "Toss winner",
        "Serve or court preference selected",
        "scroll down",
        "scroll down",
        "Start Playing control on completed toss",
    ]


def test_complete_toss_resumes_when_toss_winner_is_already_selected():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {"page_source": "Match Toss\nWhat did Self choose?"},
    )()
    actions = []
    scoring._visible = lambda _locator: False
    scoring._select_toss_preference = lambda: actions.append("preference")

    def click_start_playing():
        actions.append("start")
        scoring.driver.page_source = "Score\nTab 1 of 7"

    scoring._click_start_playing = click_start_playing
    scoring._scoring_screen_is_open = lambda: "Score\nTab 1 of 7" in (
        scoring.driver.page_source
    )

    class ImmediateWait:
        def until(self, condition, message=""):
            assert condition(scoring.driver), message

    scoring.wait = ImmediateWait()

    def unexpected_click(locator):
        raise AssertionError(f"Unexpected toss click: {locator}")

    scoring._click = unexpected_click

    scoring.complete_toss()

    assert actions == ["preference", "start"]


def test_toss_preference_uses_click_gesture_and_waits_for_selected_preference():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    actions = []

    class Choice:
        rect = {"x": 380, "y": 841, "width": 292, "height": 243}

        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

    class StartPlaying:
        def is_displayed(self):
            return False

        def is_enabled(self):
            return False

    class Driver:
        page_source = (
            '<hierarchy><node content-desc="Match Toss"/>'
            '<node class="android.widget.ImageView" content-desc="Serve"/></hierarchy>'
        )

        def get_window_size(self):
            return {"width": 720, "height": 1570}

        def find_elements(self, by, value):
            if (by, value) in scoring.TOSS_CHOICE_LOCATORS:
                return [Choice()]
            if (by, value) in scoring.START_SCORE_PLAYING_LOCATORS:
                return [StartPlaying()]
            return []

        def execute_script(self, script, arguments):
            actions.append((script, arguments))
            self.page_source = (
                '<hierarchy><node class="android.widget.ImageView" '
                'content-desc="Serve"><node class="android.widget.CheckBox" '
                'checked="true"/></node></hierarchy>'
            )

    scoring.driver = Driver()

    class ImmediateWait:
        def until(self, condition, message=""):
            assert condition(scoring.driver), message

    scoring.wait = ImmediateWait()

    scoring._select_toss_preference()

    assert actions == [
        ("mobile: clickGesture", {"x": 526, "y": 962}),
    ]


def test_toss_preference_scrolls_partially_visible_choice_before_tapping():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    actions = []

    class Choice:
        rect = {"x": 380, "y": 1536, "width": 292, "height": 34}

        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

    class Driver:
        page_source = (
            '<hierarchy><node content-desc="Match Toss"/>'
            '<node class="android.widget.ImageView" content-desc="Serve"/></hierarchy>'
        )

        def get_window_size(self):
            return {"width": 720, "height": 1570}

        def find_elements(self, by, value):
            if (by, value) in scoring.TOSS_CHOICE_LOCATORS:
                return [Choice()]
            return []

        def swipe(self, x, start_y, _x2, end_y, _duration):
            assert start_y > end_y
            actions.append("scroll")
            Choice.rect = {"x": 380, "y": 841, "width": 292, "height": 243}

        def execute_script(self, script, arguments):
            actions.append((script, arguments))
            self.page_source = (
                '<hierarchy><node class="android.widget.ImageView" '
                'content-desc="Serve"><node class="android.widget.CheckBox" '
                'checked="true"/></node></hierarchy>'
            )

    scoring.driver = Driver()

    class ImmediateWait:
        def until(self, condition, message=""):
            assert condition(scoring.driver), message

    scoring.wait = ImmediateWait()

    scoring._select_toss_preference()

    assert actions == [
        "scroll",
        ("mobile: clickGesture", {"x": 526, "y": 962}),
    ]


def test_toss_preference_does_not_toggle_an_already_selected_choice():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    actions = []

    class Choice:
        rect = {"x": 380, "y": 841, "width": 292, "height": 243}

        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

    class Driver:
        page_source = (
            '<hierarchy><node class="android.widget.ImageView" '
            'content-desc="Serve"><node class="android.widget.CheckBox" '
            'checked="true"/></node></hierarchy>'
        )

        def get_window_size(self):
            return {"width": 720, "height": 1570}

        def execute_script(self, script, arguments):
            actions.append((script, arguments))

        def find_elements(self, by, value):
            if (by, value) in scoring.TOSS_CHOICE_LOCATORS:
                return [Choice()]
            return []

    scoring.driver = Driver()
    scoring._select_toss_preference()

    assert actions == []


def test_info_verification_waits_for_match_details_after_opening_info_tab():
    class Driver:
        page_source = "Badminton\nScore\nTab 1 of 7"

    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = Driver()
    scoring.winner_name = None
    scoring.player_names = set()
    scoring.is_doubles = False

    class ImmediateWait:
        def until(self, condition):
            if not condition(scoring.driver):
                raise TimeoutException("Info page did not load")

    scoring.wait = ImmediateWait()
    scoring._visible = lambda locator: locator in scoring.INFO_TAB_LOCATORS

    def open_info_tab(_locators, _message):
        scoring.driver.page_source = (
            "Badminton\nInfo\nTab 4 of 7\n"
            "MATCH ID\nmatch-123\nDate\nFri, 6 Nov 2026\n"
            "Time\n11:14 AM\nVenue\nSt.joseph"
        )

    scoring._click_tab_while_scrolling_horizontally = open_info_tab

    assert scoring.verify_info_ui_and_match_data()


def test_info_verification_rejects_info_tab_without_match_details():
    class Driver:
        page_source = "Badminton\nScore\nTab 1 of 7"

    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = Driver()
    scoring.winner_name = None
    scoring.player_names = set()
    scoring.is_doubles = False

    class ImmediateWait:
        def until(self, condition):
            if not condition(scoring.driver):
                raise TimeoutException("Info page did not load")

    scoring.wait = ImmediateWait()
    scoring._visible = lambda locator: locator in scoring.INFO_TAB_LOCATORS
    scoring._click_tab_while_scrolling_horizontally = lambda _locators, _message: None

    assert not scoring.verify_info_ui_and_match_data()


def test_play_now_match_scores_two_sets_and_finishes():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.winner_name = None
    scoring.player_names = set()
    scoring.driver = type("Driver", (), {"page_source": ""})()
    actions = []

    def score_set(self_user, opponent, *, use_pro_ace_points=False):
        actions.append(("score_set", self_user, opponent, use_pro_ace_points))

    scoring._score_one_set = score_set
    scoring._click_first_while_scrolling = lambda _locators, description: actions.append(
        ("click", description)
    )
    scoring._select_set_two = lambda: actions.append(("select", "Set 2"))
    scoring._review_match_settings_after_first_set = lambda: actions.append(
        ("review", "Match Settings")
    )
    scoring.verify_play_now_completed_match = lambda: actions.append(("verify",))

    scoring.score_play_now_match("user.self", "user.opponent")

    assert actions == [
        ("score_set", "user.self", "user.opponent", False),
        ("review", "Match Settings"),
        ("select", "Set 2"),
        ("score_set", "user.self", "user.opponent", True),
        ("click", "Finish match control"),
        ("verify",),
    ]
    assert scoring.winner_name == "user.self"
    assert scoring.player_names == {"user.self", "user.opponent"}


def test_play_now_match_resume_on_unstarted_set_two_scores_only_set_two():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.winner_name = None
    scoring.player_names = set()
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="Badminton · Live"/>'
                '<node content-desc="SET 2&#10;Not started&#10;00:00"/>'
                "</hierarchy>"
            )
        },
    )()
    actions = []
    scoring._score_one_set = lambda self_user, opponent, *, use_pro_ace_points=False: (
        actions.append(("score_set", self_user, opponent, use_pro_ace_points))
    )
    scoring._finish_match = lambda: actions.append("finish")

    scoring.score_play_now_match("user.self", "user.opponent")

    assert actions == [
        ("score_set", "user.self", "user.opponent", True),
        "finish",
    ]


@pytest.mark.parametrize(
    ("header", "expected_set"),
    [
        ("Badminton user.self 0 0 Set 1 00:00", 1),
        ("Badminton user.self 0 0 Set 2 02:18", 2),
        ("Other screen with Set 2", None),
    ],
)
def test_active_play_now_set_number_reads_match_header(header, expected_set):
    source = f'<hierarchy><node content-desc="{header}"/></hierarchy>'

    assert BadmintonPlayNowScoring._active_play_now_set_number(source) == expected_set


def test_active_set_two_score_screen_uses_visible_score_tab():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="Badminton user.self 0 0 Set 2"/>'
                '<node content-desc="Score&#10;Tab 1 of 7"/></hierarchy>'
            )
        },
    )()
    scoring._visible = lambda locator: locator == scoring.SCORE_TAB_LOCATORS[0]

    assert scoring._is_active_set_two_score_screen()


def test_scoring_entry_recognizes_live_first_set_screen():
    source = (
        '<hierarchy><node content-desc="user2026.09 vs Sharath208&#10;'
        'Badminton · Live&#10;Set 1 · 03:55 · Sets 0–0"/>'
        '<node content-desc="Score&#10;Tab 2 of 7"/></hierarchy>'
    )
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type("Driver", (), {"page_source": source})()
    scoring._visible = lambda locator: locator in scoring.SCORE_TAB_LOCATORS

    assert scoring._is_scoring_entry_screen_ready()


def test_scoring_entry_recognizes_live_set_when_score_tab_selector_misses():
    source = (
        '<hierarchy><node content-desc="user2026.09 vs Sharath208&#10;'
        'Badminton · Live&#10;6 – 2&#10;Set 2 · 11:21 · Sets 1–0&#10;'
        'Sharath208" displayed="true"/>'
        '<node content-desc="Score&#10;Tab 2 of 7" displayed="true"/>'
        '<node content-desc="SET 2&#10;In play&#10;11:21" displayed="true"/>'
        '</hierarchy>'
    )

    class Driver:
        page_source = source

        def find_elements(self, *_locator):
            return []

    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = Driver()

    assert scoring._is_scoring_entry_screen_ready()


def test_scoring_entry_recognizes_unstarted_set_two_screen():
    source = (
        '<hierarchy><node content-desc="Badminton · Live"/>'
        '<node content-desc="Score&#10;Tab 2 of 7"/>'
        '<node content-desc="SET 2&#10;Not started&#10;00:00"/></hierarchy>'
    )
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type("Driver", (), {"page_source": source})()
    scoring._visible = lambda locator: locator in scoring.SCORE_TAB_LOCATORS

    assert scoring._is_scoring_entry_screen_ready()


def test_scoring_entry_recognizes_early_set_confirmation_with_dynamic_team_names():
    source = (
        '<hierarchy><node content-desc="End set 1 early?"/>'
        '<node content-desc="No side has reached the set target yet. '
        'North Stars \U0001f3f8 leads 7 – 3, so North Stars \U0001f3f8 wins this set. '
        'Scores for this set can no longer be changed."/></hierarchy>'
    )
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type("Driver", (), {"page_source": source})()

    assert scoring._set_end_confirmation_number(source) == 1
    assert scoring._early_set_dialog_leading_scores(source) == (
        "North Stars \U0001f3f8",
        7,
        3,
    )
    assert scoring._is_scoring_entry_screen_ready()


def test_complete_scoring_flow_resumes_early_set_confirmation_with_dynamic_sides(
    monkeypatch,
):
    early_confirmation = (
        '<hierarchy><node content-desc="End set 1 early?"/>'
        '<node content-desc="No side has reached the set target yet. '
        'North Stars \U0001f3f8 leads 7 – 3, so North Stars \U0001f3f8 wins this set. '
        'Scores for this set can no longer be changed."/></hierarchy>'
    )
    live_set_two = (
        '<hierarchy><node content-desc="Badminton · Live · Set 2"/>'
        '<node content-desc="North Stars \U0001f3f8 0 sets 0 '
        'South Bay \U0001f3f8 0 sets 0"/></hierarchy>'
    )
    driver = type("Driver", (), {"page_source": early_confirmation})()
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = driver
    scoring.timeout = 1
    scoring.player_names = set()
    scoring.winner_name = None
    scoring.is_doubles = True
    actions = []

    class ImmediateWait:
        def __init__(self, _driver, _timeout):
            pass

        def until(self, condition, message=""):
            result = condition(driver)
            if not result:
                raise TimeoutException(message)
            return result

    def confirm_set(_locators, description):
        actions.append(description)
        driver.page_source = live_set_two

    scoring._close_match_tools_if_open = lambda: None
    scoring._click_first = confirm_set
    scoring._score_one_set = lambda self_side, opponent_side, *, use_pro_ace_points: actions.append(
        ("score_set", self_side, opponent_side, use_pro_ace_points)
    )
    scoring._finish_match = lambda: actions.append("finish")
    monkeypatch.setattr(
        "pages.badminton_playnow_scoring.WebDriverWait",
        ImmediateWait,
    )

    scoring.complete_match_scoring_flow()

    assert actions == [
        "Confirm End set",
        ("score_set", "North Stars \U0001f3f8", "South Bay \U0001f3f8", True),
        "finish",
    ]
    assert scoring.winner_name == "North Stars \U0001f3f8"
    assert scoring.player_names == {
        "North Stars \U0001f3f8",
        "South Bay \U0001f3f8",
    }


def test_completed_match_result_screen_is_recognized_from_header_and_tabs():
    source = (
        '<hierarchy><node content-desc="user2026.09 vs Sharath208&#10;'
        'Badminton · Completed"/>'
        '<node content-desc="Summary&#10;Tab 2 of 6"/>'
        '<node content-desc="Stats&#10;Tab 3 of 6"/>'
        '<node content-desc="Squads&#10;Tab 4 of 6"/>'
        '<node content-desc="Logs&#10;Tab 5 of 6"/>'
        '<node content-desc="Photos&#10;Tab 6 of 6"/></hierarchy>'
    )
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)

    assert scoring._is_completed_match_result_screen(source)


def test_complete_scoring_flow_verifies_completed_match_before_waiting_for_scoring_screen():
    source = (
        '<hierarchy><node content-desc="user2026.09 vs Sharath208&#10;'
        'Badminton · Completed"/>'
        '<node content-desc="Summary&#10;Tab 2 of 6"/>'
        '<node content-desc="Stats&#10;Tab 3 of 6"/>'
        '<node content-desc="Squads&#10;Tab 4 of 6"/>'
        '<node content-desc="Logs&#10;Tab 5 of 6"/>'
        '<node content-desc="Photos&#10;Tab 6 of 6"/></hierarchy>'
    )
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.player_names = set()
    scoring.winner_name = None
    scoring.is_doubles = False
    scoring.driver = type("Driver", (), {"page_source": source})()
    actions = []
    scoring.verify_play_now_completed_match = lambda: actions.append("verify")

    class UnexpectedWait:
        def until(self, *_args, **_kwargs):
            raise AssertionError("Should not wait for a live scoring screen")

    scoring.wait = UnexpectedWait()

    scoring.complete_match_scoring_flow()

    assert actions == ["verify"]
    assert scoring.winner_name == "user2026.09"
    assert scoring.player_names == {"user2026.09", "Sharath208"}


def test_complete_scoring_flow_closes_match_tools_before_waiting_for_scoring_screen():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {"page_source": "<hierarchy><node content-desc='Match tools'/></hierarchy>"},
    )()
    actions = []

    def visible(locator):
        return (
            locator in scoring.CLOSE_MATCH_TOOLS_LOCATORS
            and "match tools" in scoring.driver.page_source.casefold()
        )

    def click_first(locators, message):
        assert locators == scoring.CLOSE_MATCH_TOOLS_LOCATORS
        actions.append("close Match tools")
        scoring.driver.page_source = (
            "<hierarchy><node content-desc='Badminton · Live'/></hierarchy>"
        )

    class ImmediateWait:
        calls = 0

        def until(self, condition, message=""):
            self.calls += 1
            if self.calls == 1:
                assert condition(scoring.driver), message
                return
            actions.append("wait for scoring entry")
            raise TimeoutException(message)

    scoring._is_completed_match_result_screen = lambda _source: False
    scoring._visible = visible
    scoring._click_first = click_first
    scoring._is_scoring_entry_screen_ready = lambda: False
    scoring.wait = ImmediateWait()

    with pytest.raises(
        TimeoutException,
        match="The app did not restore a recognizable scoring entry screen",
    ):
        scoring.complete_match_scoring_flow()

    assert actions == ["close Match tools", "wait for scoring entry"]


def test_play_now_match_resume_on_set_two_does_not_replay_set_one():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.winner_name = None
    scoring.player_names = set()
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="Badminton user.self 0 0 '
                'Set 2 02:18"/></hierarchy>'
            )
        },
    )()
    actions = []
    scoring._score_one_set = lambda self_user, opponent, *, use_pro_ace_points=False: (
        actions.append(("score_set", self_user, opponent, use_pro_ace_points))
    )
    scoring._click_first_while_scrolling = lambda _locators, label: actions.append(
        ("click", label)
    )
    scoring.verify_play_now_completed_match = lambda: actions.append(("verify",))

    scoring.score_play_now_match("user.self", "user.opponent")

    assert actions == [
        ("score_set", "user.self", "user.opponent", True),
        ("click", "Finish match control"),
        ("verify",),
    ]


def test_complete_scoring_flow_resumes_verified_set_two_confirmation():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.player_names = set()
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="End set 2? user.self 7 - 3 user.opponent. '
                'Scores for this set can no longer be changed."/></hierarchy>'
            )
        },
    )()
    scoring._end_set_confirmation_is_open = lambda: True
    actions = []
    scoring._end_set = lambda self_user, opponent: actions.append(
        ("end_set", self_user, opponent)
    )
    scoring._click_first_while_scrolling = lambda _locators, label: actions.append(
        ("click", label)
    )
    scoring.verify_play_now_completed_match = lambda: actions.append(("verify",))

    scoring.complete_match_scoring_flow()

    assert actions == [
        ("end_set", "user.self", "user.opponent"),
        ("click", "Finish match control"),
        ("verify",),
    ]
    assert scoring.winner_name == "user.self"
    assert scoring.player_names == {"user.self", "user.opponent"}


def test_complete_scoring_flow_resumes_verified_set_one_confirmation():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.player_names = set()
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="End set 1? user.self 7 - 3 user.opponent. '
                'Scores for this set can no longer be changed."/></hierarchy>'
            )
        },
    )()
    scoring._end_set_confirmation_is_open = lambda: True
    actions = []

    def end_set(self_user, opponent):
        actions.append(("end_set", self_user, opponent))
        scoring.driver.page_source = (
            '<hierarchy><node content-desc="Badminton user.self 0 0 Set 2"/></hierarchy>'
        )

    scoring._end_set = end_set
    scoring._score_one_set = lambda self_user, opponent, *, use_pro_ace_points=False: (
        actions.append(("score_set", self_user, opponent, use_pro_ace_points))
    )
    scoring._finish_match = lambda: actions.append(("finish",))
    scoring._click_first_while_scrolling = lambda _locators, label: actions.append(
        ("click", label)
    )

    scoring.complete_match_scoring_flow()

    assert actions == [
        ("end_set", "user.self", "user.opponent"),
        ("score_set", "user.self", "user.opponent", True),
        ("finish",),
    ]


def test_pro_audit_returns_to_quick_and_checks_expected_controls():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    actions = []
    scoring._click_first_while_scrolling = lambda _locators, description: actions.append(
        description
    )
    scoring._visible_clickable_labels = lambda: {
        "quick",
        "pro",
        "pause",
        "end set",
        "ace point",
        "serve in rally goes on",
        "service fault point to them",
    }
    scoring._pro_mode_view_signature = lambda: ()
    scoring._scroll_pro_mode_score_view = lambda: False

    controls = scoring.inspect_pro_mode_and_return_quick()

    assert actions == ["Pro mode", "Return to Quick mode"]
    assert "ace point" in controls
    assert "service fault point to them" in controls


def test_pro_audit_collects_controls_until_score_view_reaches_bottom():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    screens = [
        {
            "quick", "pro", "pause", "end set", "ace point",
        },
        {
            "quick", "pro", "pause", "serve in rally goes on",
        },
        {
            "quick", "pro", "pause", "service fault point to them",
        },
        {
            "quick", "pro", "pause", "service fault point to them",
        },
    ]
    current_view = [0]
    scrolls = []
    scoring._visible_clickable_labels = lambda: screens[current_view[0]]
    scoring._pro_mode_view_signature = lambda: (
        "top", "middle", "bottom"
    )[min(current_view[0], 2)]

    def scroll_to_next_view():
        scrolls.append("scroll")
        current_view[0] = min(current_view[0] + 1, len(screens) - 1)
        return True

    scoring._scroll_pro_mode_score_view = scroll_to_next_view

    controls = scoring._audit_pro_mode_controls()

    assert controls == set().union(*screens[:3])
    assert len(scrolls) == 3


@pytest.mark.parametrize(
    ("starting_scores", "expected_action_types"),
    [
        (
            {0: 0, 1: 0},
            ("ace", "fault", "ace", "fault"),
        ),
        (
            {0: 1, 1: 1},
            ("ace", "fault"),
        ),
        (
            {0: 1, 1: 0},
            ("ace", "fault", "fault"),
        ),
    ],
)
def test_pro_mode_scores_both_sides_to_two_without_manual_selection(
    starting_scores,
    expected_action_types,
):
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    actions = []
    sequence = []
    wait_messages = []
    scores = dict(starting_scores)
    serving_side = [1]

    class ImmediateWait:
        def until(self, condition, message):
            sequence.append(("wait", message))
            wait_messages.append(message)
            result = condition(None)
            assert result, message
            return result

    scoring.wait = ImmediateWait()
    scoring.driver = type("Driver", (), {"page_source": "score"})()
    scoring._visible = lambda _locator: True
    current_mode = ["quick"]
    scoring._active_set_scores = lambda _source: (
        ("K kittu", scores[0], "Badminton Double Team 2", scores[1])
        if current_mode[0] == "quick"
        else None
    )

    scoring._pro_mode_active_set_score_map = (
        lambda _source, _self_user, _opponent: (
            dict(scores) if current_mode[0] == "pro" else None
        )
    )
    def audit_pro_controls():
        sequence.append(("audit", "Pro"))
        actions.append("audit Pro")
        return {
            "quick",
            "pro",
            "pause",
            "end set",
            "ace point",
            "serve in rally goes on",
            "service fault point to them",
        }

    scoring._audit_pro_mode_controls = audit_pro_controls

    def click_control(locators, description):
        sequence.append(("click", description))
        actions.append((locators, description))
        if description == "Pro mode" or description.startswith("Return to Pro"):
            current_mode[0] = "pro"
        elif locators == scoring.ACE_POINT_LOCATORS:
            scores[serving_side[0]] += 1
        elif locators == scoring.SERVICE_FAULT_POINT_TO_THEM_LOCATORS:
            other_side = 1 - serving_side[0]
            scores[other_side] += 1
            serving_side[0] = other_side
        elif description.startswith("Quick mode"):
            current_mode[0] = "quick"

    scoring._click_first_while_scrolling = click_control

    controls = scoring._score_ace_points_in_pro_mode(
        "K kittu",
        "kittu",
    )

    point_clicks = [
        action
        for action in actions
        if isinstance(action, tuple)
        and len(action) == 2
        and action[0] in (
            scoring.ACE_POINT_LOCATORS,
            scoring.SERVICE_FAULT_POINT_TO_THEM_LOCATORS,
        )
    ]
    expected_locators = {
        "ace": scoring.ACE_POINT_LOCATORS,
        "fault": scoring.SERVICE_FAULT_POINT_TO_THEM_LOCATORS,
    }
    assert [action[0] for action in point_clicks] == [
        expected_locators[action_type] for action_type in expected_action_types
    ]
    assert actions[0] == (scoring.PRO_MODE_LOCATORS, "Pro mode")
    assert actions[-2:] == [
        "audit Pro",
        (scoring.QUICK_MODE_LOCATORS, "Quick mode to verify Pro Ace Points"),
    ]
    assert "Pro Ace Point control did not appear" in wait_messages
    assert wait_messages.count("Ace Point did not register for the active side") == 1
    assert wait_messages.count("Ace Point did not register for the serving side") == (
        expected_action_types.count("ace") - 1
    )
    assert wait_messages.count("Service fault did not register for the other side") == (
        expected_action_types.count("fault")
    )
    assert "ace point" in controls
    assert scores == {0: 2, 1: 2}


@pytest.mark.parametrize(
    ("header", "score", "expected"),
    [
        (
            "user.self vs user.opponent",
            "1–0",
            {0: 1, 1: 0},
        ),
        (
            "user.opponent vs user.self",
            "0-1",
            {0: 0, 1: 1},
        ),
        (
            "K kittu vs Badminton Double Team 2",
            "1-0",
            {0: 1, 1: 0},
        ),
        (
            "user.self vs user.opponent",
            "0\ufffd1",
            {0: 0, 1: 1},
        ),
    ],
)
def test_pro_mode_score_parser_reads_rally_log_in_displayed_side_order(
    header,
    score,
    expected,
):
    source = (
        f'<hierarchy><node content-desc="{header}"/>'
        '<node content-desc="RALLY LOG&#10;1 rallies&#10;'
        f'{score}&#10;user.self · Ace"/></hierarchy>'
    )
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)

    assert scoring._pro_mode_active_set_score_map(
        source,
        "user.self",
        "user.opponent",
    ) == expected


@pytest.mark.parametrize(
    ("source", "first_side", "second_side", "expected"),
    [
        (
            '<hierarchy><node content-desc="Sharath208 serves"/></hierarchy>',
            "user.self",
            "Sharath208",
            1,
        ),
        (
            '<hierarchy><node content-desc="user.self serves"/></hierarchy>',
            "user.self",
            "Sharath208",
            0,
        ),
    ],
)
def test_pro_mode_serving_side_is_identified_from_visible_labels(
    source,
    first_side,
    second_side,
    expected,
):
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)

    assert scoring._pro_mode_serving_side(
        source,
        first_side,
        second_side,
    ) == expected


def test_pro_mode_serving_side_uses_ordered_display_labels_not_match_names():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)

    assert scoring._pro_mode_serving_side(
        '<hierarchy><node content-desc="K kittu serves"/></hierarchy>',
        "K kittu",
        "Badminton Double Team 2",
    ) == 0


@pytest.mark.parametrize(
    ("side_marker", "expected_side"),
    [("US", 0), ("THEM", 1)],
)
def test_pro_mode_serving_side_uses_rally_side_marker(
    side_marker,
    expected_side,
):
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    source = (
        '<hierarchy><node content-desc="Rally 1 '
        f'{side_marker} user2026.20 serves Badminton Double Team 26.20 '
        'user2026.09 receives"/></hierarchy>'
    )

    assert scoring._pro_mode_serving_side(
        source,
        "K kittu",
        "Badminton Double Team 26.20",
    ) == expected_side


def test_pro_mode_fails_when_an_ace_point_changes_both_sides():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    actions = []
    scores = {0: 0, 1: 0}
    current_mode = ["quick"]

    class ImmediateWait:
        def until(self, condition, message):
            result = condition(None)
            assert result, message
            return result

    scoring.wait = ImmediateWait()
    scoring.driver = type("Driver", (), {"page_source": "score"})()
    scoring._visible = lambda _locator: True
    scoring._active_set_scores = lambda _source: (
        ("Self Side", scores[0], "Opponent Side", scores[1])
        if current_mode[0] == "quick"
        else None
    )
    scoring._pro_mode_active_set_score_map = (
        lambda _source, _self_user, _opponent: (
            dict(scores) if current_mode[0] == "pro" else None
        )
    )
    scoring._audit_pro_mode_controls = lambda: {"ace point"}

    def click_control(locators, description):
        actions.append((locators, description))
        if description == "Pro mode" or description.startswith("Return to Pro"):
            current_mode[0] = "pro"
        elif description.startswith("Quick mode"):
            current_mode[0] = "quick"
        elif locators == scoring.ACE_POINT_LOCATORS:
            scores[0] += 1
            scores[1] += 1

    scoring._click_first_while_scrolling = click_control

    with pytest.raises(
        AssertionError,
        match="Unexpected Pro score after Ace Point for the active side",
    ):
        scoring._score_ace_points_in_pro_mode("user.self", "user.opponent")

    assert scores == {0: 1, 1: 1}
    assert actions == [
        (scoring.PRO_MODE_LOCATORS, "Pro mode"),
        (scoring.ACE_POINT_LOCATORS, "Ace Point for the active side"),
        (
            scoring.QUICK_MODE_LOCATORS,
            "Return to Quick mode after Pro scoring failure",
        ),
    ]


def test_player_selection_uses_exact_accessibility_description():
    assert BadmintonPlayNowScoring._username_locators("Sharath208") == (
        (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().description("Sharath208")',
        ),
    )


@pytest.mark.parametrize(
    ("scoring_class", "expected_pro_points_per_side"),
    [
        (BadmintonPlayNowScoring, 2),
        (BallBadmintonPlayNowScoring, 2),
        (VolleyballPlayNowScoring, 2),
        (ThrowballPlayNowScoring, 2),
        (SepakTakrawPlayNowScoring, 2),
    ],
)
def test_pro_points_are_counted_within_the_seven_point_target(
    scoring_class,
    expected_pro_points_per_side,
):
    scoring = scoring_class.__new__(scoring_class)
    scoring.driver = type("Driver", (), {"page_source": "Live Score"})()
    actions = []
    scoring._start_unstarted_set_if_needed = lambda: actions.append("start set")
    scoring._score_set_two_pro_points = lambda self_user, opponent: (
        actions.append(("Pro special points", opponent)) or True
    )
    scoring._click_point_for_player = (
        lambda username, *, undo=False, side_index=None: actions.append(
            (username, undo)
        )
    )
    scoring._end_set = lambda *_players: actions.append("end set")

    scoring._score_one_set(
        "user.self",
        "user.opponent",
        use_pro_ace_points=True,
    )

    assert actions[:2] == [
        "start set",
        ("Pro special points", "user.opponent"),
    ]
    self_points = sum(1 for action in actions if action == ("user.self", False))
    opponent_points = sum(
        1 for action in actions if action == ("user.opponent", False)
    )
    assert opponent_points == 3 - expected_pro_points_per_side
    assert actions.count(("user.self", True)) == 1
    self_quick_points = self_points - actions.count(("user.self", True))
    assert self_quick_points + expected_pro_points_per_side == 7
    assert opponent_points + expected_pro_points_per_side == 3
    assert actions[-1] == "end set"


def test_pro_helper_uses_quick_when_the_pro_control_is_missing():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="K kittu 0 sets 0 '
                'B Badminton_FB05 0 sets 0"/></hierarchy>'
            )
        },
    )()
    actions = []

    def click_control(_locators, label):
        actions.append(label)
        raise TimeoutException("Pro control is absent")

    scoring._click_first_while_scrolling = click_control

    assert scoring._score_set_two_pro_points("K kittu", "Badminton_FB05") is False
    assert actions == ["Pro mode"]


def test_pro_helper_returns_to_quick_when_pro_controls_are_missing():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="K kittu 0 sets 0 '
                'B Badminton_FB05 0 sets 0"/></hierarchy>'
            )
        },
    )()
    actions = []

    class MissingAceWait:
        def until(self, _condition, message=""):
            assert message == "Pro Ace Point control did not appear"
            raise TimeoutException(message)

    scoring.wait = MissingAceWait()
    scoring._visible = lambda locator: locator in scoring.QUICK_MODE_LOCATORS
    scoring._click_first_while_scrolling = (
        lambda _locators, label: actions.append(label)
    )

    assert scoring._score_set_two_pro_points("K kittu", "Badminton_FB05") is False
    assert actions == [
        "Pro mode",
        "Return to Quick mode when Pro scoring is unavailable",
    ]


def test_second_set_uses_all_quick_points_when_pro_mode_is_unavailable():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type("Driver", (), {"page_source": "Live Score"})()
    actions = []
    scoring._start_unstarted_set_if_needed = lambda: None
    scoring._score_set_two_pro_points = lambda *_players: False
    scoring._click_point_for_player = (
        lambda username, *, undo=False, side_index=None: actions.append(
            (username, undo)
        )
    )
    scoring._end_set = lambda *_players: actions.append("end set")

    scoring._score_one_set(
        "user.self",
        "user.opponent",
        use_pro_ace_points=True,
    )

    self_points = sum(1 for action in actions if action == ("user.self", False))
    opponent_points = sum(
        1 for action in actions if action == ("user.opponent", False)
    )
    assert self_points - actions.count(("user.self", True)) == 7
    assert opponent_points == 3
    assert actions[-1] == "end set"


def test_match_settings_are_audited_then_match_tools_closed():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    actions = []
    state = {"close_tools": False}
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                "<hierarchy>Match tools MATCH SETTINGS Abandon match</hierarchy>"
            )
        },
    )()

    def click(locator):
        assert locator == scoring.MATCH_SETTINGS_BUTTON
        actions.append("open Settings")
        state["close_tools"] = True

    def visible(locator):
        if locator in scoring.CLOSE_MATCH_TOOLS_LOCATORS:
            return state["close_tools"]
        return False

    class ImmediateWait:
        def until(self, condition, message=""):
            assert condition(None), message

    def click_while_scrolling(locators, message):
        actions.append(message)
        assert locators == scoring.SETTINGS_CANCEL_LOCATORS

    def click_first(locators, message):
        actions.append(message)
        assert locators == scoring.CLOSE_MATCH_TOOLS_LOCATORS
        state["close_tools"] = False
        scoring.driver.page_source = "<hierarchy>Score</hierarchy>"

    scoring._click = click
    scoring._visible = visible
    scoring.wait = ImmediateWait()
    scoring._match_settings_options = lambda: (
        actions.append(("inspect settings", "Quick mode")) or ("Quick mode",)
    )
    scoring._click_first_while_scrolling = click_while_scrolling
    scoring._click_first = click_first

    scoring._review_match_settings_after_first_set()

    assert actions == [
        "open Settings",
        ("inspect settings", "Quick mode"),
        "Close match tools",
    ]


def test_settings_review_closes_match_tools_when_resuming_from_open_drawer():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {"page_source": "<hierarchy>Match tools MATCH SETTINGS</hierarchy>"},
    )()
    actions = []
    state = {"close_tools": True}
    scoring._visible = lambda locator: (
        locator in scoring.CLOSE_MATCH_TOOLS_LOCATORS and state["close_tools"]
    )

    class ImmediateWait:
        def until(self, condition, message=""):
            assert condition(None), message

    scoring.wait = ImmediateWait()
    scoring._match_settings_options = lambda: (
        actions.append(("inspect settings", "Quick mode")) or ("Quick mode",)
    )

    def click_first(locators, message):
        assert locators == scoring.CLOSE_MATCH_TOOLS_LOCATORS
        actions.append(message)
        state["close_tools"] = False
        scoring.driver.page_source = "<hierarchy>Score</hierarchy>"

    scoring._click_first = click_first
    scoring._click = lambda _locator: pytest.fail(
        "Should not tap the settings icon when Match tools is already open"
    )

    scoring._review_match_settings_after_first_set()

    assert actions == [
        ("inspect settings", "Quick mode"),
        "Close match tools",
    ]


def test_settings_review_accepts_cancel_closing_match_tools():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    state = {"settings_open": False, "tools_open": False}
    scoring.driver = type(
        "Driver",
        (),
        {"page_source": "<hierarchy>Score</hierarchy>"},
    )()

    def visible(locator):
        if locator in scoring.CLOSE_MATCH_TOOLS_LOCATORS:
            return state["tools_open"]
        if locator in scoring.SETTINGS_CANCEL_LOCATORS:
            return state["settings_open"]
        return False

    class ImmediateWait:
        def until(self, condition, message=""):
            assert condition(None), message

    def click(locator):
        assert locator == scoring.MATCH_SETTINGS_BUTTON
        state["settings_open"] = True
        state["tools_open"] = True
        scoring.driver.page_source = "<hierarchy>Match tools Quick mode</hierarchy>"

    def click_while_scrolling(locators, _message):
        assert locators == scoring.SETTINGS_CANCEL_LOCATORS
        state["settings_open"] = False
        state["tools_open"] = False
        scoring.driver.page_source = "<hierarchy>Score</hierarchy>"

    scoring._click = click
    scoring._visible = visible
    scoring.wait = ImmediateWait()
    scoring._match_settings_options = lambda: ("Quick mode",)
    scoring._click_first_while_scrolling = click_while_scrolling
    scoring._click_first = lambda *_args: pytest.fail(
        "Should not close Match tools a second time after Cancel closes it"
    )

    scoring._review_match_settings_after_first_set()

    assert state == {"settings_open": False, "tools_open": False}


def test_match_settings_options_reads_visible_labels():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)

    class Driver:
        page_source = (
            '<hierarchy><node content-desc="Match tools" displayed="true"/>'
            '<node content-desc="Scoring format" displayed="true"/>'
            '<node text="Quick mode" displayed="true"/></hierarchy>'
        )

        def find_elements(self, *_locator):
            return []

    scoring.driver = Driver()

    assert scoring._match_settings_options() == (
        "Match tools",
        "Scoring format",
        "Quick mode",
    )


def test_score_one_set_resumes_existing_partial_score_instead_of_replaying_points():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="user.self&#10;0 sets&#10;5&#10;'
                'user.opponent&#10;0 sets&#10;2"/></hierarchy>'
            )
        },
    )()
    actions = []
    scoring._start_unstarted_set_if_needed = lambda: actions.append("start set")
    scoring._end_set = lambda *players: actions.append(("complete", *players))
    scoring._click_point_for_player = lambda *_args, **_kwargs: actions.append(
        "replay point"
    )

    scoring._score_one_set("user.self", "user.opponent")

    assert actions == [
        "start set",
        ("complete", "user.self", "user.opponent"),
    ]


def test_score_one_set_repairs_partial_pro_score_before_finishing():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="K kittu&#10;0 sets&#10;0&#10;'
                'Badminton Double Team 26.20&#10;0 sets&#10;1"/></hierarchy>'
            )
        },
    )()
    actions = []
    scoring._start_unstarted_set_if_needed = lambda: None
    scoring._end_set_confirmation_is_open = lambda: False
    scoring._unfinished_set_scores = lambda _source: None
    scoring._score_ace_points_in_pro_mode = lambda *players: actions.append(
        ("repair Pro score", *players)
    )
    scoring._end_set = lambda *players: actions.append(("finish set", *players))

    scoring._score_one_set(
        "K kittu",
        "kittu",
        use_pro_ace_points=True,
    )

    assert actions == [
        ("repair Pro score", "K kittu", "kittu"),
        ("finish set", "K kittu", "kittu"),
    ]


def test_score_one_set_surfaces_pro_mode_scoring_failure():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="K kittu&#10;0 sets&#10;0&#10;'
                'Badminton_FB05&#10;0 sets&#10;0"/></hierarchy>'
            )
        },
    )()
    actions = []
    scoring._start_unstarted_set_if_needed = lambda: None

    def failed_pro_scoring(*_players):
        raise AssertionError("Pro score could not be verified")

    scoring._score_ace_points_in_pro_mode = failed_pro_scoring
    scoring._click_point_for_player = (
        lambda _username, *, side_index, undo=False: actions.append(
            ("point", side_index, undo)
        )
    )
    scoring._end_set = lambda *_players: actions.append("end set")

    with pytest.raises(AssertionError, match="Pro score could not be verified"):
        scoring._score_one_set(
            "K kittu",
            "Badminton_FB05",
            use_pro_ace_points=True,
        )

    assert actions == []


def test_match_completion_detects_two_finished_seven_three_sets():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.winner_name = "user.self"
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                "Set 2 Finished; user.self 2 sets; user.opponent 0 sets"
            )
        },
    )()

    assert scoring._play_now_match_is_complete()


def test_match_completion_detects_match_decided_summary():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.winner_name = "user.self"
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                "Match decided; user.self; 2 sets; Points per set "
                "S1 7 3 S2 7 3"
            )
        },
    )()

    assert scoring._play_now_match_is_complete()


def test_result_score_verification_accepts_summary_points_per_set_layout():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)

    scoring._assert_winning_score_is_shown(
        "Summary",
        "POINTS PER SET | S1 | 7 | 3 | S2 | 7 | 3",
    )


def test_end_set_action_prefers_exact_accessibility_description():
    assert BadmintonPlayNowScoring.END_SET_LOCATORS[0] == (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("End set")',
    )


def test_scrolling_starts_inside_scroll_view_and_moves_toward_top_first():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)

    class Element:
        rect = {"x": 0, "y": 506, "width": 720, "height": 1064}

        def __init__(self):
            self.clicked = False

        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

        def click(self):
            self.clicked = True

    scroll_view = Element()
    control = Element()

    class Driver:
        control_visible = False

        def __init__(self):
            self.swipes = []

        def get_window_size(self):
            return {"width": 720, "height": 1570}

        @property
        def page_source(self):
            return (
                '<hierarchy><android.widget.ScrollView '
                'class="android.widget.ScrollView" bounds="[0,506][720,1570]" '
                'displayed="true"/></hierarchy>'
            )

        def find_elements(self, by, value):
            return [control] if self.control_visible else []

        def swipe(self, start_x, start_y, end_x, end_y, duration):
            self.swipes.append((start_x, start_y, end_x, end_y, duration))
            if start_y >= scroll_view.rect["y"] and end_y > start_y:
                self.control_visible = True

    scoring.driver = Driver()

    scoring._click_first_while_scrolling(
        (("accessibility id", "End set"),),
        "End set control at target score",
    )

    first_swipe = scoring.driver.swipes[0]
    assert first_swipe[1] >= scroll_view.rect["y"]
    assert first_swipe[3] > first_swipe[1]
    assert control.clicked


def test_finish_match_uses_requested_exact_description_first():
    assert BadmintonPlayNowScoring.FINISH_MATCH_LOCATORS[0] == (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Finish match")',
    )


def test_scoring_set_awards_seven_to_self_and_three_to_opponent():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    actions = []
    driver = type("Driver", (), {"page_source": "Live Score"})()
    scoring.driver = driver
    scoring._click_point_for_player = (
        lambda username, *, undo=False, side_index=None: actions.append(
            (username, undo)
        )
    )
    scoring._end_set = lambda *players: actions.append(("end set", *players))

    scoring._score_one_set("user.self", "user.opponent")

    expected_actions = [
        ("user.self", False),
        ("user.self", False),
        ("user.self", False),
    ] + [("user.opponent", False)] * 3 + [
        ("user.self", False),
        ("user.self", False),
        ("user.self", False),
        ("user.self", True),
    ] + [("user.self", False)] * 2 + [
        ("end set", "user.self", "user.opponent"),
    ]
    assert actions == expected_actions


def test_end_set_is_not_clicked_before_both_target_scores(monkeypatch):
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="user.self&#10;0 sets&#10;6&#10;'
                'user.opponent&#10;0 sets&#10;2"/></hierarchy>'
            )
        },
    )()
    scoring.driver = driver
    actions = []
    scoring._click_first_while_scrolling = lambda _locators, label: actions.append(label)
    scoring._click_first = lambda _locators, label: actions.append(label)
    scoring._click_point_for_player = (
        lambda username, *, undo=False, side_index=None: actions.append(
            ("point", username)
        )
    )

    class ImmediateWait:
        def __init__(self, _driver, _timeout):
            pass

        def until(self, condition, message=""):
            if not condition(driver):
                raise TimeoutException(message)

    monkeypatch.setattr(
        "pages.badminton_playnow_scoring.WebDriverWait",
        ImmediateWait,
    )

    with pytest.raises(TimeoutException, match="did not update the live score"):
        scoring._end_set("user.self", "user.opponent")

    assert actions == [("point", "user.opponent")]


def test_end_set_is_clicked_after_live_score_reaches_seven_to_three(monkeypatch):
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="user.self&#10;0 sets&#10;7&#10;'
                'user.opponent&#10;0 sets&#10;3"/></hierarchy>'
            )
        },
    )()
    scoring.driver = driver
    actions = []

    class ImmediateWait:
        def __init__(self, _driver, _timeout):
            pass

        def until(self, condition, message=""):
            result = condition(driver)
            if not result:
                raise TimeoutException(message)
            return result

    def click_while_scrolling(_locators, label):
        actions.append(label)
        driver.page_source = (
            "End set 1? user.self 7 - 3 user.opponent. "
            "Scores for this set can no longer be changed."
        )

    def click_first(_locators, label):
        actions.append(label)
        if label == "Confirm End set":
            driver.page_source = "Set 1 Finished"

    scoring._click_first_while_scrolling = click_while_scrolling
    scoring._click_first = click_first
    monkeypatch.setattr(
        "pages.badminton_playnow_scoring.WebDriverWait",
        ImmediateWait,
    )

    scoring._end_set("user.self", "user.opponent")

    assert actions == [
        "End set control at target score",
        "Confirm End set",
    ]


def test_end_set_uses_side_order_when_display_names_differ(monkeypatch):
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="K&#10;kittu&#10;0 sets&#10;7&#10;'
                'R&#10;Rishi 2026.1 Badminton Team&#10;0 sets&#10;3"/>'
                "</hierarchy>"
            )
        },
    )()
    scoring.driver = driver
    actions = []

    class ImmediateWait:
        def __init__(self, _driver, _timeout):
            pass

        def until(self, condition, message=""):
            result = condition(driver)
            if not result:
                raise TimeoutException(message)
            return result

    def click_while_scrolling(_locators, label):
        actions.append(label)
        driver.page_source = (
            "End set 1? K kittu 7 - 3 Rishi 2026.1 Badminton Team. "
            "Scores for this set can no longer be changed."
        )

    def click_first(_locators, label):
        actions.append(label)
        if label == "Confirm End set":
            driver.page_source = "Set 1 Finished"

    scoring._click_first_while_scrolling = click_while_scrolling
    scoring._click_first = click_first
    monkeypatch.setattr(
        "pages.badminton_playnow_scoring.WebDriverWait",
        ImmediateWait,
    )

    scoring._end_set("Self Team", "Opponent Team")

    assert actions == [
        "End set control at target score",
        "Confirm End set",
    ]


def test_end_set_uses_ordered_scores_when_display_names_differ(monkeypatch):
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)

    class Driver:
        def __init__(self):
            self.read_count = 0
            self.current_source = (
                '<hierarchy><node content-desc="user.self&#10;0 sets&#10;'
                '7&#10;user.opponent&#10;0 sets&#10;3"/></hierarchy>'
            )

        @property
        def page_source(self):
            self.read_count += 1
            if self.read_count == 1:
                return (
                    '<hierarchy><node content-desc="user.other&#10;0 sets&#10;'
                    '7&#10;user.other2&#10;0 sets&#10;3"/></hierarchy>'
                )
            return self.current_source

    driver = Driver()
    scoring.driver = driver
    actions = []

    class ImmediateWait:
        def __init__(self, _driver, _timeout):
            pass

        def until(self, condition, message=""):
            result = condition(driver)
            if not result:
                raise TimeoutException(message)
            return result

    def click_while_scrolling(_locators, label):
        actions.append(label)
        driver.current_source = (
            "End set 1? user.self 7 - 3 user.opponent. "
            "Scores for this set can no longer be changed."
        )

    def click_first(_locators, label):
        actions.append(label)
        if label == "Confirm End set":
            driver.current_source = "Set 1 Finished"

    scoring._click_first_while_scrolling = click_while_scrolling
    scoring._click_first = click_first
    monkeypatch.setattr(
        "pages.badminton_playnow_scoring.WebDriverWait",
        ImmediateWait,
    )

    scoring._end_set("user.self", "user.opponent")

    assert actions == [
        "End set control at target score",
        "Confirm End set",
    ]


@pytest.mark.parametrize(
    ("source", "expected_set"),
    [
        (
            '<hierarchy><node content-desc="SET 1&#10;Not started&#10;00:00"/>'
            '<node content-desc="Set 2"/></hierarchy>',
            1,
        ),
        (
            '<hierarchy><node content-desc="Set 1"/>'
            '<node content-desc="SET 2&#10;Not started&#10;00:00"/></hierarchy>',
            2,
        ),
        ("<hierarchy><node content-desc=\"Live score\"/></hierarchy>", None),
    ],
)
def test_unstarted_set_number_uses_the_selected_set_panel(source, expected_set):
    assert BadmintonPlayNowScoring._unstarted_set_number(source) == expected_set


def test_unstarted_second_set_uses_start_set_two_control():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="Set 1"/>'
                '<node content-desc="SET 2&#10;Not started&#10;00:00"/></hierarchy>'
            )
        },
    )()
    actions = []
    scoring._click_first_while_scrolling = lambda _locators, description: actions.append(
        description
    )

    scoring._start_unstarted_set_if_needed()

    assert actions == ["Start set 2"]


def test_select_set_two_activates_the_start_prompt():
    actions = []

    class Driver:
        page_source = (
            '<hierarchy><node content-desc="Start set 2 to begin scoring." '
            'bounds="[28,1058][692,1134]" displayed="true"/></hierarchy>'
        )

        def execute_script(self, script, arguments):
            actions.append((script, arguments))
            self.page_source = (
                '<hierarchy><node content-desc="SET 2&#10;Not started&#10;'
                '00:00"/></hierarchy>'
            )

    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = Driver()

    class ImmediateWait:
        def until(self, condition, message=""):
            assert condition(scoring.driver), message

    scoring.wait = ImmediateWait()

    scoring._select_set_two()

    assert actions == [
        ("mobile: clickGesture", {"x": 360, "y": 1096}),
    ]


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        (
            "Set 1 is not finished. Score now: "
            "user2026.20 6 � 2 user2026.258.",
            ("user2026.20", 6, "user2026.258", 2),
        ),
        ("Set 1 is not finished. Check the score.", None),
        (
            "Set 1 is finished. Score now: user.self 7 - 3 user.opponent.",
            None,
        ),
    ],
)
def test_unfinished_set_score_parsing(source, expected):
    assert BadmintonPlayNowScoring._unfinished_set_scores(source) == expected


def test_set_end_scores_to_target_before_opening_confirmation(monkeypatch):
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    actions = []
    driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="user.self&#10;0 sets&#10;6&#10;'
                'user.opponent&#10;0 sets&#10;2"/></hierarchy>'
            )
        },
    )()
    scoring.driver = driver

    def click_first(_locators, description):
        actions.append(description)
        if description == "Confirm End set":
            driver.page_source = "Set 1 Finished"

    class ImmediateWait:
        def __init__(self, _driver, _timeout):
            pass

        def until(self, condition, message=""):
            result = condition(driver)
            if not result:
                raise TimeoutException(message)
            return result

    def click_point(username, *, side_index=None, undo=False):
        actions.append(("point", username))
        current = scoring._active_set_score_map(driver.page_source)
        current[username.casefold()] += 1
        driver.page_source = (
            '<hierarchy><node content-desc="user.self&#10;0 sets&#10;'
            f'{current["user.self"]}&#10;user.opponent&#10;0 sets&#10;'
            f'{current["user.opponent"]}"/></hierarchy>'
        )

    def open_confirmation(_locators, label):
        actions.append(label)
        driver.page_source = (
            "End set 1? user.self 7 - 3 user.opponent. "
            "Scores for this set can no longer be changed."
        )

    scoring._click_point_for_player = click_point
    scoring._click_first_while_scrolling = open_confirmation
    scoring._click_first = click_first
    monkeypatch.setattr(
        "pages.badminton_playnow_scoring.WebDriverWait",
        ImmediateWait,
    )

    scoring._end_set("user.self", "user.opponent")

    assert actions == [
        ("point", "user.opponent"),
        ("point", "user.self"),
        "End set control at target score",
        "Confirm End set",
    ]


def test_set_end_accepts_automatically_opened_confirmation_after_last_point(monkeypatch):
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    actions = []
    driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="user.self&#10;0 sets&#10;6&#10;'
                'user.opponent&#10;0 sets&#10;2"/></hierarchy>'
            )
        },
    )()
    scoring.driver = driver

    class ImmediateWait:
        def __init__(self, _driver, _timeout):
            pass

        def until(self, condition, message=""):
            result = condition(driver)
            if not result:
                raise TimeoutException(message)
            return result

    def click_point(username, *, side_index=None, undo=False):
        actions.append(("point", username))
        if username == "user.self":
            driver.page_source = (
                "End set 1? user.self 7 - 3 user.opponent. "
                "Scores for this set can no longer be changed."
            )
        else:
            driver.page_source = (
                '<hierarchy><node content-desc="user.self&#10;0 sets&#10;6&#10;'
                'user.opponent&#10;0 sets&#10;3"/></hierarchy>'
            )

    def click_first(_locators, description):
        actions.append(description)
        if description == "Confirm End set":
            driver.page_source = "Set 1 Finished"

    scoring._click_point_for_player = click_point
    scoring._click_first = click_first
    monkeypatch.setattr(
        "pages.badminton_playnow_scoring.WebDriverWait",
        ImmediateWait,
    )

    scoring._end_set("user.self", "user.opponent")

    assert actions == [
        ("point", "user.opponent"),
        ("point", "user.self"),
        "Confirm End set",
    ]


@pytest.mark.parametrize(
    ("initial_scores", "expected_actions"),
    [
        (
            {"user.self": 5, "user.opponent": 4},
            [
                ("undo", "user.opponent"),
                ("point", "user.self"),
                ("point", "user.self"),
                "End set control at target score",
                "Confirm End set",
            ],
        ),
        (
            {"user.self": 8, "user.opponent": 3},
            [
                ("undo", "user.self"),
                "End set control at target score",
                "Confirm End set",
            ],
        ),
    ],
)
def test_set_end_corrects_scores_above_and_below_target(
    monkeypatch,
    initial_scores,
    expected_actions,
):
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.timeout = 1
    actions = []
    scores = dict(initial_scores)

    def update_score_source():
        scoring.driver.page_source = (
            '<hierarchy><node content-desc="user.self&#10;0 sets&#10;'
            f'{scores["user.self"]}&#10;user.opponent&#10;0 sets&#10;'
            f'{scores["user.opponent"]}"/></hierarchy>'
        )

    class ImmediateWait:
        def __init__(self, _driver, _timeout):
            pass

        def until(self, condition, message=""):
            result = condition(scoring.driver)
            if not result:
                raise TimeoutException(message)
            return result

    scoring.driver = type("Driver", (), {"page_source": ""})()
    update_score_source()

    def click_point(username, *, side_index=None, undo=False):
        actions.append(("undo" if undo else "point", username))
        scores[username.casefold()] += -1 if undo else 1
        update_score_source()

    def click_end_control(_locators, label):
        actions.append(label)
        assert scores == {"user.self": 7, "user.opponent": 3}
        scoring.driver.page_source = (
            "End set 2? user.self 7 - 3 user.opponent. "
            "Scores for this set can no longer be changed."
        )

    def click_confirmation(_locators, label):
        actions.append(label)
        scoring.driver.page_source = "Set 2 Finished"

    scoring._click_point_for_player = click_point
    scoring._click_first_while_scrolling = click_end_control
    scoring._click_first = click_confirmation
    monkeypatch.setattr(
        "pages.badminton_playnow_scoring.WebDriverWait",
        ImmediateWait,
    )

    scoring._end_set("user.self", "user.opponent")

    assert actions == expected_actions


def test_set_end_cancels_incomplete_confirmation_scores_to_target_then_retries(
    monkeypatch,
):
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    actions = []
    driver = type(
        "Driver",
        (),
        {
            "page_source": (
                "End set 1? user.self 7 - 2 user.opponent. "
                "Scores for this set can no longer be changed."
            )
        },
    )()
    scoring.driver = driver

    def click_first(_locators, description):
        actions.append(description)
        if description == "Cancel confirmation before target score":
            driver.page_source = (
                '<hierarchy><node content-desc="user.self&#10;0 sets&#10;7&#10;'
                'user.opponent&#10;0 sets&#10;2"/></hierarchy>'
            )
        elif description == "Confirm End set":
            driver.page_source = "Set 1 Finished"

    scoring._click_first = click_first

    class ImmediateWait:
        def __init__(self, _driver, _timeout):
            pass

        def until(self, condition, message=""):
            result = condition(driver)
            if not result:
                raise TimeoutException(message)
            return result

    def click_point(username, *, side_index=None, undo=False):
        actions.append(("point", username))
        driver.page_source = (
            '<hierarchy><node content-desc="user.self&#10;0 sets&#10;7&#10;'
            'user.opponent&#10;0 sets&#10;3"/></hierarchy>'
        )

    def open_confirmation(_locators, label):
        actions.append(label)
        driver.page_source = (
            "End set 1? user.self 7 - 3 user.opponent. "
            "Scores for this set can no longer be changed."
        )

    scoring._click_point_for_player = click_point
    scoring._click_first_while_scrolling = open_confirmation
    monkeypatch.setattr(
        "pages.badminton_playnow_scoring.WebDriverWait",
        ImmediateWait,
    )

    scoring._end_set("user.self", "user.opponent")

    assert actions == [
        "Cancel confirmation before target score",
        ("point", "user.opponent"),
        "End set control at target score",
        "Confirm End set",
    ]


def test_live_set_score_parser_reads_two_player_scores():
    source = (
        '<hierarchy><node content-desc="user.self&#10;0 sets&#10;7&#10;'
        'user.opponent&#10;0 sets&#10;3"/></hierarchy>'
    )

    assert BadmintonPlayNowScoring._active_set_scores(source) == (
        "user.self",
        7,
        "user.opponent",
        3,
    )


def test_live_set_score_parser_accepts_display_names_and_preserves_side_order():
    source = (
        '<hierarchy><node content-desc="Kurnool Kings&#10;0 sets&#10;0&#10;'
        'North Stars&#10;0 sets&#10;0"/></hierarchy>'
    )

    assert BadmintonPlayNowScoring._active_set_scores(source) == (
        "Kurnool Kings",
        0,
        "North Stars",
        0,
    )


def test_active_score_maps_top_and_bottom_sides_without_name_matching():
    source = (
        '<hierarchy><node content-desc="K&#10;kittu&#10;0 sets&#10;7&#10;'
        'R&#10;Rishi 2026.1 Badminton Team&#10;0 sets&#10;3"/>'
        "</hierarchy>"
    )

    assert BadmintonPlayNowScoring._active_set_score_map_for_players(
        source,
        "Self Team",
        "Opponent Team",
    ) == {"self team": 7, "opponent team": 3}


def test_active_score_maps_duplicate_display_names_by_side_position():
    source = (
        '<hierarchy><node content-desc="Same Name&#10;0 sets&#10;7&#10;'
        'Same Name&#10;0 sets&#10;3"/></hierarchy>'
    )

    assert BadmintonPlayNowScoring._active_set_score_map_for_players(
        source,
        "Self Team",
        "Opponent Team",
    ) == {"self team": 7, "opponent team": 3}


@pytest.mark.parametrize(
    ("header", "expected_sides", "is_doubles"),
    [
        (
            "user2026.09 vs Sharath208 Badminton Live",
            ("user2026.09", "Sharath208"),
            False,
        ),
        (
            "Kurnool Kings vs North Stars Badminton Doubles Live",
            ("Kurnool Kings", "North Stars"),
            True,
        ),
    ],
)
def test_remember_match_people_parses_dynamic_match_header(
    header,
    expected_sides,
    is_doubles,
):
    source = f'<hierarchy><node content-desc="{header}"/></hierarchy>'
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.winner_name = None
    scoring.player_names = set()
    scoring.is_doubles = False

    scoring._remember_match_people(source)

    assert scoring.winner_name == expected_sides[0]
    assert scoring.player_names == set(expected_sides)
    assert scoring.is_doubles is is_doubles


def test_set_end_confirmation_parser_accepts_non_username_opponent():
    source = (
        '<hierarchy><node content-desc="End set 1?"/>'
        '<node content-desc="user2026.09 7 – 3 Sharath208&#10;'
        'Scores for this set can no longer be changed."/></hierarchy>'
    )

    assert BadmintonPlayNowScoring._set_dialog_scores(source) == (
        "user2026.09",
        7,
        "Sharath208",
        3,
    )


@pytest.mark.parametrize(
    ("top_side", "bottom_side"),
    [
        ("user2026.09", "Sharath208"),
        ("Kurnool Kings", "North Stars"),
    ],
)
def test_scoring_uses_top_side_as_self_and_bottom_side_as_opponent(
    top_side,
    bottom_side,
):
    source = (
        f'<hierarchy><node content-desc="{top_side} 0 sets 0 '
        f'{bottom_side} 0 sets 0"/></hierarchy>'
    )
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.winner_name = bottom_side
    scoring.player_names = set()

    scoring._remember_match_people(source)

    assert scoring.winner_name == top_side
    assert scoring.player_names == {top_side, bottom_side}


def test_live_score_resume_recovers_opponent_when_winner_is_already_known():
    source = (
        '<hierarchy><node content-desc="Badminton · Live · Set 1"/>'
        '<node content-desc="Score&#10;Tab 2 of 7"/>'
        '<node content-desc="user2026.09 0 sets 0 Sharath208 0 sets 0"/>'
        "</hierarchy>"
    )
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type("Driver", (), {"page_source": source})()
    scoring.winner_name = "user2026.09"
    scoring.player_names = set()
    scoring._is_scoring_entry_screen_ready = lambda: True
    scoring._finish_match_confirmation_is_open = lambda _source: False
    scoring._set_end_confirmation_number = lambda _source: None
    scoring._end_set_confirmation_is_open = lambda: False
    scoring._visible = lambda _locator: True
    scoring.verify_info_ui_and_match_data = lambda: True
    scoring.open_live_scoring = lambda: None
    scored_sides = []
    scoring.score_play_now_match = lambda self_side, opponent_side: scored_sides.append(
        (self_side, opponent_side)
    )

    scoring.complete_match_scoring_flow()

    assert scored_sides == [("user2026.09", "Sharath208")]


def test_end_set_confirmation_is_detected_before_clicking_end_again():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                "End set 2? Scores for this set can no longer be changed."
            )
        },
    )()

    assert scoring._end_set_confirmation_is_open()


def test_early_end_set_confirmation_is_verified_and_confirmed(monkeypatch):
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="End set 1 early? '
                'No side has reached the set target yet. '
                'user.self leads 7 - 3, so user.self wins this set. '
                'Scores for this set can no longer be changed."/></hierarchy>'
            )
        },
    )()
    scoring.driver = driver
    scoring.timeout = 1

    class ImmediateWait:
        def __init__(self, _driver, _timeout):
            pass

        def until(self, condition, message=""):
            result = condition(driver)
            if not result:
                raise TimeoutException(message)
            return result

    def click_first(_locators, message):
        assert message == "Confirm End set"
        driver.page_source = "Set 1 Finished"

    scoring._click_first = click_first
    monkeypatch.setattr(
        "pages.badminton_playnow_scoring.WebDriverWait",
        ImmediateWait,
    )

    scoring._end_set("user.self", "user.opponent")


def test_early_end_set_confirmation_matches_team_name_without_avatar_initial(
    monkeypatch,
):
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="End set 1 early? '
                'No side has reached the set target yet. '
                'kittu leads 7 – 3, so kittu wins this set. '
                'Scores for this set can no longer be changed."/></hierarchy>'
            )
        },
    )()
    scoring.driver = driver
    scoring.timeout = 1
    actions = []

    class ImmediateWait:
        def __init__(self, _driver, _timeout):
            pass

        def until(self, condition, message=""):
            result = condition(driver)
            if not result:
                raise TimeoutException(message)
            return result

    def click_first(_locators, message):
        actions.append(message)
        driver.page_source = "Set 1 Finished"

    scoring._click_first = click_first
    monkeypatch.setattr(
        "pages.badminton_playnow_scoring.WebDriverWait",
        ImmediateWait,
    )

    scoring._end_set("K kittu", "Rishi 2026.1 Badminton Team")

    assert actions == ["Confirm End set"]


def test_early_end_set_confirmation_fails_when_leader_side_is_ambiguous():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                "End set 1 early? No side has reached the set target yet. "
                "Unmatched Player leads 7 - 3, so Unmatched Player wins this set. "
                "Scores for this set can no longer be changed."
            )
        },
    )()

    with pytest.raises(
        AssertionError,
        match="Cannot map the early set dialog leader to the top or bottom side",
    ):
        scoring._end_set("Self Team", "Opponent Team")


def test_early_end_set_dialog_reorders_opponent_lead_into_side_order():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)

    assert scoring._set_dialog_scores_for_players(
        "End set 1 early? opponent leads 7 - 3, so opponent wins this set.",
        "self",
        "opponent",
    ) == ("self", 3, "opponent", 7)


def test_end_set_confirmation_retries_until_dialog_closes(monkeypatch):
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    driver = type(
        "Driver",
        (),
        {
            "page_source": (
                "End set 1? user.self 7 - 3 user.opponent. "
                "Scores for this set can no longer be changed."
            )
        },
    )()
    scoring.driver = driver
    clicks = []

    class ImmediateWait:
        def __init__(self, _driver, _timeout):
            pass

        def until(self, condition):
            result = condition(driver)
            if not result:
                raise TimeoutException("Condition was not met")
            return result

    def click_first(_locators, description):
        clicks.append(description)
        if len(clicks) == 3:
            driver.page_source = "Set 1 Finished"

    scoring._click_first = click_first
    monkeypatch.setattr(
        "pages.badminton_playnow_scoring.WebDriverWait",
        ImmediateWait,
    )

    scoring._end_set("user.self", "user.opponent")

    assert clicks == ["Confirm End set"] * 3


def test_end_set_confirmation_fails_after_retry_limit(monkeypatch):
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    driver = type(
        "Driver",
        (),
        {
            "page_source": (
                "End set 1? user.self 7 - 3 user.opponent. "
                "Scores for this set can no longer be changed."
            )
        },
    )()
    scoring.driver = driver
    clicks = []

    class ImmediateWait:
        def __init__(self, _driver, _timeout):
            pass

        def until(self, condition):
            result = condition(driver)
            if not result:
                raise TimeoutException("Condition was not met")
            return result

    scoring._click_first = lambda _locators, description: clicks.append(description)
    monkeypatch.setattr(
        "pages.badminton_playnow_scoring.WebDriverWait",
        ImmediateWait,
    )

    with pytest.raises(TimeoutException, match="remained open after 3 attempts"):
        scoring._end_set("user.self", "user.opponent")

    assert clicks == ["Confirm End set"] * 3


def test_set_end_score_parser_reads_labels_from_android_hierarchy():
    source = (
        '<hierarchy><node content-desc="End set 1?"/>'
        '<node content-desc="user.self 7 &#xfffd; 2 user.opponent&#10;'
        'Scores for this set can no longer be changed."/></hierarchy>'
    )

    assert BadmintonPlayNowScoring._set_dialog_scores(source) == (
        "user.self",
        7,
        "user.opponent",
        2,
    )


def test_result_score_verification_accepts_en_dash():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)

    scoring._assert_winning_score_is_shown("Summary", "Set 1: 7 – 3; Set 2: 7 – 3")


def test_result_score_verification_accepts_set_by_set_player_rows():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.winner_name = "user2026.20"

    scoring._assert_winning_score_is_shown(
        "Summary",
        "SET BY SET Set 1 Set 2 "
        "user2026.20 7 7 user2026.258 3 3",
    )


@pytest.mark.parametrize(
    "scoring_class",
    [
        BadmintonPlayNowScoring,
        PickleballPlayNowScoring,
        SepakTakrawPlayNowScoring,
        SquashPlayNowScoring,
        TableTennisPlayNowScoring,
        ThrowballPlayNowScoring,
        VolleyballPlayNowScoring,
    ],
)
def test_set_result_verification_accepts_display_name_sides(scoring_class):
    scoring = scoring_class.__new__(scoring_class)

    scoring._assert_winning_score_is_shown(
        "Summary",
        "SET BY SET Kurnool Kings 7 7 North Stars 3 3",
    )


def test_result_score_verification_rejects_wrong_set_by_set_player_rows():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.winner_name = "user2026.20"

    with pytest.raises(AssertionError, match="does not show both expected"):
        scoring._assert_winning_score_is_shown(
            "Summary",
            "SET BY SET Set 1 Set 2 "
            "user2026.20 3 3 user2026.258 7 7",
        )


def test_play_now_result_verifies_winner_and_timeline_completion_without_hidden_scores():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.winner_name = "kittu"
    scoring.player_names = {"K kittu", "Badminton_FB05"}
    scoring.is_doubles = False
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                "Timeline Stats Squads Logs Photos Match completed successfully"
            )
        },
    )()
    clicked_tabs = []
    scoring._click_first_while_scrolling = (
        lambda _locators, description: clicked_tabs.append(description)
    )
    scoring._click_tab_while_scrolling_horizontally = (
        lambda _locators, description: clicked_tabs.append(description)
    )

    def audit(tab_name):
        return {
            "Play Now Summary": {
                "kittu Pts Win Ace UE SE",
                "TOP SCORER 1 kittu",
            },
            "Play Now Timeline": {"Match completed successfully."},
            "Stats": {"Stats available"},
            "Squads": {"Playing · 2", "user2026.09", "lakshmi"},
            "Logs": {"kittu won with point 1"},
            "Photos": {"Upload Image"},
        }[tab_name]

    scoring.audit_visible_ui_to_end = audit

    scoring.verify_play_now_completed_match()

    assert clicked_tabs == [
        "Play Now Summary tab",
        "Play Now Timeline tab",
        "Stats tab",
        "Squads tab",
        "Logs tab",
        "Photos tab",
    ]


def test_play_now_result_verifies_set_scores_when_summary_exposes_them():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.winner_name = "user.self"
    scoring.player_names = {"user.self", "user.opponent"}
    scoring.is_doubles = False
    scoring.driver = type(
        "Driver",
        (),
        {"page_source": "Timeline Stats Squads Logs Photos"},
    )()
    scoring._click_first_while_scrolling = lambda *_args: None
    scoring._click_tab_while_scrolling_horizontally = lambda *_args: None
    tabs = {
        "Play Now Summary": {
            "user.self won 2-0 user.opponent",
            "SET BY SET S1 S2 SETS user.self 7 7 2 user.opponent 3 3 0",
            "POINTS PER SET S1 7 3 S2 7 3",
        },
        "Play Now Timeline": {"Match completed successfully."},
        "Stats": {"Stats available"},
        "Squads": {"user.self", "user.opponent"},
        "Logs": {"user.self won with point 1"},
        "Photos": {"Upload Image"},
    }
    scoring.audit_visible_ui_to_end = lambda tab_name: tabs[tab_name]

    scoring.verify_play_now_completed_match()


def test_play_now_result_uses_photos_when_the_results_have_no_timeline():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.winner_name = "user.self"
    scoring.player_names = {"user.self", "user.opponent"}
    scoring.is_doubles = False
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                "Info Summary Stats Squads Logs Photos"
            )
        },
    )()
    actions = []
    tab_content = {
        "Play Now Summary": {
            "user.self",
            "SET BY SET user.self 7 7 user.opponent 3 3",
        },
        "Stats": {"Stats available"},
        "Squads": {"user.self", "user.opponent"},
        "Logs": {"user.self won with point 1"},
        "Photos": {"Upload Image"},
    }
    scoring._click_first_while_scrolling = (
        lambda _locators, description: actions.append(description)
    )
    scoring._click_tab_while_scrolling_horizontally = (
        lambda _locators, description: actions.append(description)
    )
    scoring.audit_visible_ui_to_end = lambda tab: tab_content[tab]

    scoring.verify_play_now_completed_match()

    assert actions == [
        "Play Now Summary tab",
        "Stats tab",
        "Squads tab",
        "Logs tab",
        "Photos tab",
    ]


def test_horizontal_result_tab_navigation_swipes_toward_offscreen_tabs():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    actions = []

    class Element:
        def is_displayed(self):
            return True

        def is_enabled(self):
            return True

        def click(self):
            actions.append("clicked target tab")

    class Driver:
        page_source = (
            '<hierarchy><node content-desc="Info Tab 1 of 6" '
            'bounds="[34,208][146,268]" displayed="true"/></hierarchy>'
        )

        def get_window_size(self):
            return {"width": 720, "height": 1570}

        def find_elements(self, *_locator):
            return [Element()] if any(
                action[0] == "swipe" for action in actions
            ) else []

        def swipe(self, *coordinates):
            actions.append(("swipe", *coordinates))

    scoring.driver = Driver()

    scoring._click_tab_while_scrolling_horizontally(
        (("accessibility id", "Photos"),),
        "Photos tab",
    )

    assert actions == [
        ("swipe", 612, 238, 144, 238, 400),
        "clicked target tab",
    ]


def test_play_now_acceptance_continues_from_score_page_through_scoring(monkeypatch):
    flow = BadmintonPlayNowMatchAcceptance.__new__(BadmintonPlayNowMatchAcceptance)
    flow.self_user = Account("self@example.invalid")
    flow.opponent = Account("opponent@example.invalid")
    flow.completed_steps = []
    flow.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                "user.self user.opponent scorer score"
            )
        },
    )()

    actions = []

    class Scoring:
        GO_FOR_TOSS = "go-for-toss"
        FLIP_COIN = "flip-coin"
        TOSS_WINNER_LOCATORS = ("toss-winner",)
        TOSS_CHOICE_LOCATORS = ("toss-choice",)
        START_SCORE_PLAYING = "start-playing"

        def verify_info_ui_and_match_data(self):
            actions.append("verify-info")
            return True

        def open_live_scoring(self):
            actions.append("open-live")

        def score_play_now_match(self, self_username, opponent_username):
            actions.append(("score", self_username, opponent_username))

    class ImmediateWait:
        def until(self, condition, message=""):
            assert condition(flow.driver), message

    flow.scoring = Scoring()
    flow.wait = ImmediateWait()
    flow._click_first = lambda _locators, description: actions.append(description)
    flow._visible_element = lambda locator: object() if locator == "toss-winner" else False

    flow._complete_toss_and_score_match()

    assert actions == [
        "Go For Toss",
        "Flip Coin",
        "Toss winner selection",
        "Toss decision",
        "Continue from completed toss to Score page",
        "verify-info",
        "open-live",
        ("score", "self", "opponent"),
    ]
    assert flow.completed_steps == [
        "toss completed; Score page verified",
        "two-set Play Now scoring completed",
    ]


def test_finish_match_confirmation_accepts_display_name_with_avatar_initial():
    scoring = BadmintonPlayNowScoring.__new__(BadmintonPlayNowScoring)
    scoring.winner_name = "K kittu"
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="Finish match?"/>'
                '<node content-desc="kittu wins 2–0. The result will be saved '
                'and the match closed."/></hierarchy>'
            )
        },
    )()
    clicked = []

    class ImmediateWait:
        def until(self, condition, message=""):
            assert condition(scoring.driver), message

    def click(_locators, description):
        clicked.append(description)
        scoring.driver.page_source = "<hierarchy/>"

    scoring.wait = ImmediateWait()
    scoring._click_first_while_scrolling = click

    scoring._confirm_finish_match_if_prompted()

    assert clicked == ["Confirm Finish match"]
    assert scoring.winner_name == "kittu"


@pytest.mark.integration
@pytest.mark.destructive
def test_set_match_scoring_flow(driver):
    scoring = BadmintonPlayNowScoring(driver)
    scoring.complete_match_scoring_flow()
