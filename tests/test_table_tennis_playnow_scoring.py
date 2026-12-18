import pytest
from selenium.common.exceptions import TimeoutException

from pages.table_tennis_playnow_scoring import TableTennisPlayNowScoring


def test_table_tennis_scoring_targets_seven_three_sets():
    assert TableTennisPlayNowScoring.PLAY_NOW_SET_SCORE == 7
    assert TableTennisPlayNowScoring.PLAY_NOW_OPPONENT_SCORE == 3


def test_table_tennis_score_verification_requires_two_seven_three_sets():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)

    scoring._assert_winning_score_is_shown(
        "Summary",
        "Set 1: 7-3; Set 2: 7-3",
    )

    with pytest.raises(AssertionError, match="Table Tennis set scores"):
        scoring._assert_winning_score_is_shown(
            "Summary",
            "Set 1: 7-5; Set 2: 7-5",
        )

    scoring._assert_winning_score_is_shown(
        "Summary",
        "SET BY SET Set 1 Set 2 user2026.10 7 7 user2026.457 3 3",
    )


def test_live_table_tennis_score_card_reads_exact_player_names_and_scores():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)

    class Driver:
        page_source = (
            '<hierarchy><node content-desc="TableTennis&#10;user2026.20&#10;'
            '3 – 0&#10;Set 1&#10;user2026.258&#10;1 watching">'
            '<node content-desc="user2026.20&#10;0 sets&#10;3&#10;'
            'user2026.258&#10;0 sets&#10;0" bounds="[28,452][692,1250]"/>'
            "</node></hierarchy>"
        )

    scoring.driver = Driver()

    assert scoring._live_table_tennis_player_scores() == {
        "user2026.20": 3,
        "user2026.258": 0,
    }


def test_doubles_score_card_strips_numeric_avatar_badges_from_team_names():
    source = (
        '<hierarchy><node content-desc="2&#10;2026.17 Table Tennis&#10;'
        '0 sets&#10;0&#10;2&#10;2026.437 tt doubles&#10;0 sets&#10;0"/>'
        "</hierarchy>"
    )

    assert TableTennisPlayNowScoring._active_set_score_map(source) == {
        "2026.17 table tennis": 0,
        "2026.437 tt doubles": 0,
    }


def test_doubles_scorer_username_matches_its_team_display_name():
    assert TableTennisPlayNowScoring._score_side_matches_scorer(
        "2026.17 table tennis",
        "user2026.17",
    )
    assert not TableTennisPlayNowScoring._score_side_matches_scorer(
        "2026.437 tt doubles",
        "user2026.17",
    )


@pytest.mark.parametrize(
    ("set_number", "expected_actions"),
    [
        (1, ["quick", "start"]),
        (2, ["start"]),
    ],
)
def test_score_card_preparation_uses_quick_for_set_one_and_starts_set(
    set_number,
    expected_actions,
):
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="TableTennis 0 – 0 Sets"/>'
                '<node content-desc="Not started"/></hierarchy>'
            )
        },
    )()
    actions = []
    start_locators = (
        scoring.START_SET_ONE_LOCATORS
        if set_number == 1
        else scoring.START_SET_TWO_LOCATORS
    )
    scoring._visible = lambda locator: locator in start_locators
    scoring._click_first_while_scrolling = (
        lambda locators, _message: actions.append(
            "quick" if locators == scoring.QUICK_MODE_LOCATORS else "unexpected"
        )
    )
    scoring._start_unstarted_set_if_needed = lambda: actions.append("start")
    scoring._active_set_score_map = lambda _source: {"player-a": 0, "player-b": 0}
    scoring.wait = type(
        "Wait",
        (),
        {
            "until": lambda _wait, condition, message: (
                condition(None) or pytest.fail(message)
            )
        },
    )()

    scoring._prepare_live_score_card()

    assert actions == expected_actions


def test_unstarted_set_uses_table_tennis_header_when_status_is_a_separate_node():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="TableTennis user-a 0 – 0 '
                'Sets user-b"/><node content-desc="Not started"/>'
                "</hierarchy>"
            )
        },
    )()
    actions = []
    scoring._visible = lambda locator: locator in scoring.START_SET_ONE_LOCATORS
    scoring._click_first_while_scrolling = (
        lambda locators, label: actions.append(
            (
                "start set 1"
                if locators == scoring.START_SET_ONE_LOCATORS
                else "unexpected",
                label,
            )
        )
    )

    scoring._start_unstarted_set_if_needed()

    assert actions == [("start set 1", "Start set 1")]


def test_active_set_does_not_try_starting_when_another_set_is_not_started():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="TableTennis · Live Set 1 · 00:22"/>'
                '<node content-desc="Set 2 Not started"/>'
                '<node content-desc="user2026.17 0 sets 0 user2026.16 0 sets 0"/>'
                '<node content-desc="Point" clickable="true" enabled="true"/>'
                "</hierarchy>"
            )
        },
    )()
    scoring._visible = lambda locator: locator in scoring.ADD_POINT_LOCATORS
    actions = []
    scoring._click_first_while_scrolling = (
        lambda locators, label: actions.append((locators, label))
    )

    scoring._start_unstarted_set_if_needed()

    assert actions == []


def test_complete_flow_prepares_score_card_before_reading_live_scores():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="TableTennis Set 1 '
                'Not started Tab 2 of 7"/></hierarchy>'
            )
        },
    )()
    scoring.winner_name = "player-a"
    scoring.player_names = set()
    scoring._is_completed_results_screen = lambda _source: False
    scoring._is_match_decided_screen = lambda _source: False
    scoring._is_table_tennis_screen = lambda _source: True
    scoring._is_current_match_details_screen = lambda _source: True
    scoring.verify_info_ui_and_match_data = lambda: True
    actions = []
    scoring.open_live_scoring = lambda: actions.append("open score")
    scoring._prepare_live_score_card = lambda: actions.append("prepare")

    def read_scores():
        actions.append("read scores")
        return {"player-a": 0, "player-b": 0}

    scoring._live_table_tennis_player_scores = read_scores
    scoring.score_play_now_match = lambda *_players: actions.append("score")

    scoring.complete_match_scoring_flow()

    assert actions == ["open score", "prepare", "read scores", "score"]


def test_active_play_now_set_number_reads_table_tennis_header():
    source = (
        '<hierarchy><node content-desc="TableTennis&#10;user2026.20&#10;'
        '1 – 0&#10;Set 2&#10;user2026.457"/></hierarchy>'
    )

    assert TableTennisPlayNowScoring._active_play_now_set_number(source) == 2


def test_active_play_now_set_number_reads_finished_set_card():
    source = (
        '<hierarchy><node content-desc="TableTennis&#10;user2026.20&#10;'
        '2 – 0&#10;Sets&#10;user2026.457"/>'
        '<node content-desc="SET 2&#10;Finished&#10;00:24&#10;Set 2: '
        'user2026.20 7 – 3 user2026.457"/></hierarchy>'
    )

    assert TableTennisPlayNowScoring._active_play_now_set_number(source) == 2


def test_current_match_details_screen_is_recognized_for_resume():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)
    source = (
        '<hierarchy><node content-desc="TableTennis&#10;user2026.20&#10;'
        '2 – 0&#10;Sets&#10;user2026.457"/>'
        '<node content-desc="Stats&#10;Tab 4 of 7"/></hierarchy>'
    )

    assert scoring._is_current_match_details_screen(source)


def test_current_match_details_screen_accepts_display_name_opponent():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)
    source = (
        '<hierarchy><node content-desc="user2026.09 vs Sharath208 TableTennis '
        '0 – 0 Sets"/><node content-desc="user2026.09 0 sets 0 '
        'Sharath208 0 sets 0"/><node content-desc="Score Tab 2 of 7"/></hierarchy>'
    )

    assert scoring._is_current_match_details_screen(source)


def test_scheduled_match_open_refuses_another_sports_confirmation_screen():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="Match Confirmation"/>'
                '<node content-desc="Scheduled Tennis"/></hierarchy>'
            )
        },
    )()
    clicks = []
    scoring._click_first = lambda *_args: clicks.append("clicked")

    with pytest.raises(
        AssertionError,
        match="not a Table Tennis match; refusing to score another sport",
    ):
        scoring.open_first_scheduled_match()

    assert clicks == []


def test_match_decided_screen_is_ready_to_finalize():
    source = (
        '<hierarchy><node content-desc="Match decided user2026.10 wins 2-0"/>'
        '<node content-desc="Finish match"/></hierarchy>'
    )

    assert TableTennisPlayNowScoring._is_match_decided_screen(source)


def test_completed_table_tennis_result_tabs_are_recognized_for_verification():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)
    source = (
        '<hierarchy><node content-desc="TableTennis"/>'
        '<node content-desc="Summary Tab 2 of 6"/>'
        '<node content-desc="Squads Tab 4 of 6"/></hierarchy>'
    )

    assert scoring._is_completed_results_screen(source)


def test_completed_match_verifies_each_table_tennis_result_tab():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)
    scoring.winner_name = "user2026.10"
    scoring.player_names = {"user2026.10", "user2026.457"}
    clicked_tabs = []
    tab_content = {
        "Info": {"TableTennis match info"},
        "Summary": {
            "user2026.10",
            "SET BY SET user2026.10 7 7 user2026.457 3 3",
        },
        "Stats": {"Stats"},
        "Squads": {"user2026.10"},
        "Logs": {"user2026.10 point Ace"},
        "Photos": {"Upload Image"},
    }
    scoring.verify_info_ui_and_match_data = lambda: True
    scoring._click_tab_while_scrolling_horizontally = (
        lambda _locators, name: clicked_tabs.append(name)
    )
    scoring.audit_visible_ui_to_end = lambda name: tab_content[name]

    scoring.verify_play_now_completed_match()

    assert clicked_tabs == [
        "Info tab",
        "Summary tab",
        "Stats tab",
        "Squads tab",
        "Logs tab",
        "Photos tab",
    ]


def test_score_play_now_match_resumes_directly_on_table_tennis_set_two():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="TableTennis&#10;user2026.20&#10;'
                '1 – 0&#10;Set 2&#10;user2026.457"/></hierarchy>'
            )
        },
    )()
    scoring.winner_name = None
    scoring.player_names = set()
    calls = []
    scoring._score_one_set = lambda *args, **kwargs: calls.append(
        ("score", *args, kwargs)
    )
    scoring._finish_match = lambda: calls.append("finish")

    scoring.score_play_now_match("user2026.20", "user2026.457")

    assert calls == [
        (
            "score",
            "user2026.20",
            "user2026.457",
            {"use_pro_mode_points": True},
        ),
        "finish",
    ]


def test_table_tennis_set_scoring_resumes_from_displayed_points():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="user2026.20&#10;0 sets&#10;3&#10;'
                'user2026.258&#10;0 sets&#10;0"/></hierarchy>'
            )
        },
    )()
    scored = []
    ended = []
    scoring._start_unstarted_set_if_needed = lambda: None
    scoring._score_side_to_target = lambda username, target: scored.append(
        (username, target)
    )
    scoring._end_set = lambda *players: ended.append(players)

    scoring._score_one_set("user2026.20", "user2026.258")

    assert scored == [("user2026.258", 3), ("user2026.20", 7)]
    assert ended == [("user2026.20", "user2026.258")]


@pytest.mark.parametrize(
    ("starting_score", "target", "undo"),
    [(8, 7, True), (5, 7, False)],
)
def test_table_tennis_score_to_target_undoes_excess_or_scores_missing_points(
    starting_score,
    target,
    undo,
):
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)
    scores = {"team-a": starting_score, "team-b": 3}
    actions = []
    scoring.driver = type("Driver", (), {"page_source": "live score"})()
    scoring._live_table_tennis_player_scores = lambda: dict(scores)
    scoring._active_set_score_map = lambda _source: dict(scores)

    def click_point(player, *, side_index, undo):
        actions.append((player, side_index, undo))
        scores[player.casefold()] += -1 if undo else 1

    scoring._click_point_for_player = click_point

    class Wait:
        @staticmethod
        def until(condition, message):
            result = condition(scoring.driver)
            assert result, message
            return result

    scoring.wait = Wait()

    scoring._score_side_to_target("team-a", target)

    assert actions == [("team-a", 0, undo)] * abs(starting_score - target)
    assert scores["team-a"] == target


def test_live_table_tennis_score_parser_accepts_display_name_opponent():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)

    class Driver:
        page_source = (
            '<hierarchy><node content-desc="user2026.09 0 sets 0 '
            'Sharath208 0 sets 0"/></hierarchy>'
        )

    scoring.driver = Driver()

    assert scoring._live_table_tennis_player_scores() == {
        "user2026.09": 0,
        "sharath208": 0,
    }


def test_second_set_scores_two_winning_points_in_pro_before_quick_points():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="TableTennis&#10;user2026.20&#10;'
                '0 – 0&#10;Set 2&#10;user2026.258"/>'
                '<node content-desc="user2026.20&#10;0 sets&#10;0&#10;'
                'user2026.258&#10;0 sets&#10;0"/></hierarchy>'
            )
        },
    )()
    actions = []
    scoring._start_unstarted_set_if_needed = lambda: None
    scoring._score_set_two_pro_points = lambda self_user, opponent: (
        actions.append(("Pro special points", self_user, opponent)) or True
    )
    scoring._score_side_to_target = lambda username, target: actions.append(
        (username, target)
    )
    scoring._end_set = lambda *_players: actions.append("end set")

    scoring._score_one_set(
        "user2026.20",
        "user2026.258",
        use_pro_mode_points=True,
    )

    assert actions == [
        ("Pro special points", "user2026.20", "user2026.258"),
        ("user2026.258", 3),
        ("user2026.20", 7),
        "end set",
    ]


def test_second_set_uses_all_quick_points_when_pro_is_unavailable():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)
    scoring.driver = type("Driver", (), {"page_source": "Table Tennis Set 2"})()
    actions = []
    scoring._start_unstarted_set_if_needed = lambda: None
    scoring._live_table_tennis_player_scores = lambda: {
        "user2026.20": 0,
        "user2026.258": 0,
    }
    scoring._selected_set_is_finished = lambda _source: False
    scoring._score_set_two_pro_points = lambda *_players: False
    scoring._score_side_to_target = lambda username, target: actions.append(
        (username, target)
    )
    scoring._end_set = lambda *_players: actions.append("end set")

    scoring._score_one_set(
        "user2026.20",
        "user2026.258",
        use_pro_mode_points=True,
    )

    assert actions == [
        ("user2026.258", 3),
        ("user2026.20", 7),
        "end set",
    ]


def test_finished_table_tennis_set_is_not_scored_again():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)
    scoring.driver = type(
        "Driver",
        (),
        {
            "page_source": (
                '<hierarchy><node content-desc="TableTennis&#10;user2026.20&#10;'
                '2 – 0&#10;Set 2&#10;user2026.258"/>'
                '<node content-desc="SET 2&#10;Finished&#10;Set 2: '
                'user2026.20 7 – 3 user2026.258"/>'
                '<node content-desc="user2026.20&#10;0 sets&#10;0&#10;'
                'user2026.258&#10;0 sets&#10;0"/></hierarchy>'
            )
        },
    )()
    actions = []
    scoring._start_unstarted_set_if_needed = lambda: None
    scoring._click_point_for_player = lambda username: actions.append(username)
    scoring._end_set = lambda *_players: actions.append("end set")

    scoring._live_table_tennis_player_scores = lambda: {
        "user2026.20": 7,
        "user2026.258": 3,
    }

    scoring._score_one_set("user2026.20", "user2026.258")

    assert actions == []


def test_table_tennis_toss_selects_court_before_starting():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)
    clicks = []

    class Driver:
        page_source = (
            '<hierarchy><node content-desc="Match Toss"/>'
            '<node content-desc="Coin Flipped"/>'
            '<node content-desc="What did user2026.20 choose?"/>'
            '<node content-desc="Court" clickable="true" enabled="true" '
            'bounds="[48,841][340,1084]"/>'
            '<node content-desc="Serve" clickable="true" enabled="true" '
            'bounds="[380,841][672,1084]"/>'
            '<node content-desc="Start Playing" clickable="false" enabled="false"/>'
            '</hierarchy>'
        )

        def execute_script(self, script, arguments):
            clicks.append((script, arguments))
            self.page_source = self.page_source.replace(
                'content-desc="Start Playing" clickable="false" enabled="false"',
                'content-desc="Start Playing" clickable="true" enabled="true"',
            )

    class Wait:
        def until(self, condition, message=""):
            assert condition(scoring.driver), message

    scoring.driver = Driver()
    scoring.wait = Wait()
    scoring._visible = lambda _locator: False
    scoring._click_first_while_scrolling = (
        lambda _locators, _message: setattr(
            scoring.driver,
            "page_source",
            '<hierarchy><node content-desc="TableTennis"/></hierarchy>',
        )
    )

    scoring.complete_toss()

    assert clicks == [
        ("mobile: clickGesture", {"x": 194, "y": 962})
    ]


def test_scheduled_match_action_selects_table_tennis_card_only():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)
    clicks = []

    class Driver:
        page_source = (
            '<hierarchy bounds="[0,0][720,1570]">'
            '<node bounds="[20,200][700,760]">'
            '<node content-desc="Friendly Match Badminton" '
            'bounds="[30,220][690,300]"/>'
            '<node content-desc="Go For Toss" clickable="true" '
            'bounds="[40,600][680,700]"/>'
            '</node>'
            '<node bounds="[20,800][700,1400]">'
            '<node content-desc="Friendly Match - TableTennis" '
            'bounds="[30,820][690,900]"/>'
            '<node content-desc="Start Playing" clickable="true" '
            'bounds="[40,1200][680,1300]"/>'
            '</node>'
            '</hierarchy>'
        )

        def get_window_size(self):
            return {"width": 720, "height": 1570}

        def execute_script(self, script, arguments):
            clicks.append((script, arguments))

    scoring.driver = Driver()

    scoring._click_table_tennis_scheduled_action(max_swipes=0)

    assert clicks == [
        ("mobile: clickGesture", {"x": 360, "y": 1250})
    ]


def test_scheduled_match_action_refuses_badminton_only_card():
    scoring = TableTennisPlayNowScoring.__new__(TableTennisPlayNowScoring)

    class Driver:
        page_source = (
            '<hierarchy bounds="[0,0][720,1570]">'
            '<node bounds="[20,200][700,760]">'
            '<node content-desc="Friendly Match Badminton" '
            'bounds="[30,220][690,300]"/>'
            '<node content-desc="Go For Toss" clickable="true" '
            'bounds="[40,600][680,700]"/>'
            '</node>'
            '</hierarchy>'
        )

        def get_window_size(self):
            return {"width": 720, "height": 1570}

        def swipe(self, *_args):
            pass

    scoring.driver = Driver()

    with pytest.raises(TimeoutException, match="refusing to start a match from another sport"):
        scoring._click_table_tennis_scheduled_action(max_swipes=0)
