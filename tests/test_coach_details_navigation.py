"""Positive and negative coverage for coach search, filters, and navigation."""

import logging
import os
from uuid import uuid4

import pytest
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException

from config import settings
from pages.coach_details_page import CoachDetailsPage, CoachTrainingFormPage


FEATURE = "coach_details_navigation"
log = logging.getLogger(__name__)


@pytest.fixture
def coach_details(driver):
    return CoachDetailsPage(driver)


def test_open_coach_details_from_home(coach_details):
    """Navigate Home → Menu → Coaches and open one of the top three results."""
    print("Action: Open the Coaches directory from Home.")
    coach_details.open_coach_directory()
    print("Action: Open a visible coach profile.")
    details_source = coach_details.open_coach_details()
    coach_name = coach_details.selected_coach_name
    log.info("Opened details for a coach from the first three results: %r", coach_name)

    assert coach_name.casefold() in details_source.casefold(), (
        f"Coach details hierarchy did not contain {coach_name!r} after selection"
    )
    print(f"Working: Coach details displayed for {coach_name}.")
    print("Action: Return to the Coaches directory.")
    coach_details.return_to_coach_directory()
    assert coach_details.is_coach_directory_visible(), (
        "Back navigation did not return to the Coaches directory"
    )
    print("Working: Returned to the Coaches directory.")


def test_open_second_coach_result(coach_details):
    """Open the second result to cover list selection beyond the main flow's first row."""
    print("Action: Open the Coaches directory and save its current results.")
    coach_details.open_coach_directory()
    initial_entries = coach_details.coach_entries()
    assert len(initial_entries) >= 2, (
        "Need at least two coach results to test opening the second row"
    )

    print("Action: Open coach result 2 from the top of the list.")
    details_source = coach_details.open_top_coach(2)
    coach_name = coach_details.selected_coach_name
    assert coach_name.casefold() in details_source.casefold(), (
        f"Top result 2 did not open details for {coach_name!r}"
    )
    print(f"Working: Top result 2 opened for {coach_name}.")
    coach_details.return_to_coach_directory()


@pytest.mark.parametrize(
    ("filter_name", "option", "card_line"),
    (
        ("Sport", None, 2),
        ("Location", "Andhra Pradesh", 3),
        ("Gender", "Male", None),
    ),
    ids=("sport", "location", "gender"),
)
def test_coach_filter_applies_and_can_be_cleared(
    coach_details, filter_name, option, card_line
):
    """Apply a verified filter option, check its results, then clear it."""
    print("Action: Open the Coaches directory and clear any existing filters.")
    coach_details.open_coach_directory()
    coach_details.clear_filters()

    try:
        if filter_name == "Sport" and option is None:
            visible_sports = []
            for label, _ in coach_details.coach_entries():
                lines = [line.strip() for line in label.splitlines()]
                if len(lines) > 2:
                    visible_sports.append(lines[2])
            assert visible_sports, "No visible coach card supplied a sport filter value"
            option = visible_sports[0]

        print(f"Action: Apply the {filter_name} filter with {option!r}.")
        results = coach_details.apply_filter(filter_name, option)

        assert coach_details.active_filter_count() == 1, (
            f"The {filter_name} filter was not shown as active"
        )
        assert results, f"The {filter_name} filter removed all coach results"
        if card_line is not None:
            assert all(
                len(label.splitlines()) > card_line
                and label.splitlines()[card_line].strip().casefold()
                == option.casefold()
                for label, _ in results
            ), (
                f"Not all results matched {filter_name}={option!r}: "
                f"{[name for _, name in results]}"
            )
        print(
            f"Working: {filter_name}={option} is active and "
            f"{len(results)} matching coach result(s) are displayed."
        )
    finally:
        if coach_details.is_coach_directory_visible():
            print("Action: Clear active coach filters.")
            coach_details.clear_filters()

    assert coach_details.active_filter_count() == 0, (
        "Clear all did not remove the active coach filter"
    )
    print("Working: Coach filters were cleared.")


@pytest.mark.parametrize(
    ("filter_name", "option", "message"),
    (
        ("unknown", "Archery", "Unsupported coach filter"),
        ("Sport", "   ", "filter option must not be empty"),
    ),
    ids=("unsupported-filter", "empty-option"),
)
def test_invalid_filter_input_is_rejected_without_app_interaction(
    filter_name, option, message
):
    """Reject invalid filter parameters before issuing any driver command."""
    print(f"Action: Reject invalid filter input {filter_name!r}={option!r}.")
    page = CoachDetailsPage(driver=object())

    with pytest.raises(ValueError, match=message):
        page.apply_filter(filter_name, option)
    print("Working: Invalid filter input was rejected before app interaction.")


@pytest.mark.parametrize("coach_name", ("", "   "), ids=("empty", "whitespace"))
def test_empty_coach_name_is_rejected_without_app_interaction(coach_name):
    """A missing coach name must be rejected before any driver command."""
    print(f"Action: Reject an empty coach name ({coach_name!r}) before app interaction.")
    page = CoachDetailsPage(driver=object())

    with pytest.raises(ValueError, match="coach_name must not be empty"):
        page.open_coach_details(coach_name)
    print("Working: Empty coach name was rejected without driver interaction.")


def test_unavailable_coach_is_not_selected(coach_details):
    """A name absent from the directory must not navigate to another profile."""
    print("Action: Open the Coaches directory and request a nonexistent coach.")
    coach_details.open_coach_directory()
    assert coach_details.is_coach_directory_visible(), (
        "The unavailable-coach check did not start on the Coaches directory"
    )
    unavailable_name = f"No Such Coach {uuid4()}"

    with pytest.raises(TimeoutException, match="was not present"):
        coach_details.open_coach_details(unavailable_name)

    assert coach_details.is_coach_directory_visible(), (
        "The app left the Coaches directory after an unavailable coach was requested"
    )
    print("Working: Unavailable coach was not selected; directory stayed open.")


def test_whitespace_only_coach_search_preserves_results(coach_details):
    """A whitespace-only search behaves like an empty query and preserves results."""
    query = "   "
    print("Action: Search with whitespace-only text.")
    coach_details.open_coach_directory()
    initial_entries = coach_details.coach_entries()
    results = coach_details.search_coaches(query)
    initial_names = sorted(name for _, name in initial_entries)
    result_names = sorted(name for _, name in results)
    assert result_names == initial_names, (
        "Whitespace-only search should preserve the directory results"
    )
    print("Working: Blank search preserved the current coach result list.")


def test_coach_details_tabs_scroll_and_training_form(driver):
    """Run the sequential flow in a session created by the shared driver fixture.

    Gallery is inspected and scrolled only. No upload control or photo is
    selected. The valid training form submission creates a training series.
    """
    coach_details = CoachDetailsPage(driver)
    session_id = driver.session_id
    session_url = f"{settings.APPIUM_URL.rstrip('/')}/session/{session_id}"
    print(f"Session URL before test: {session_url}")

    print("Action: Start at Home and navigate Home → Menu → Coaches.")
    home_entries = coach_details.open_coach_directory_from_home()
    print(f"Working: Coaches directory loaded with {len(home_entries)} result(s).")

    print("Action: Clear existing search and filters.")
    coach_details.clear_filters()
    coach_details.clear_coach_search()
    initial_entries = coach_details.coach_entries()
    assert initial_entries, "The Coaches directory did not show any results"

    print("Action: Search XYZ and verify the directory has no matching result.")
    unknown_results = coach_details.search_coaches("XYZ")
    assert not unknown_results, (
        f"Unknown Search XYZ unexpectedly returned {[name for _, name in unknown_results]}"
    )
    print("Working: Unknown Search XYZ returned no coach results.")

    print("Action: Clear XYZ and restore the directory results.")
    restored_entries = coach_details.clear_coach_search()
    assert restored_entries, "Clearing XYZ did not restore coach results"

    requested_coach = os.getenv("SPORTZDOM_COACH_SEARCH_QUERY", "").strip()
    if not requested_coach:
        requested_coach = restored_entries[0][1]
    print(f"Action: Search for coach {requested_coach!r}.")
    matching_entries = coach_details.search_coaches(requested_coach)
    assert matching_entries, (
        f"Search for coach {requested_coach!r} returned no results"
    )
    assert any(
        requested_coach.casefold() in coach_name.casefold()
        for _, coach_name in matching_entries
    ), f"Search results did not match {requested_coach!r}"

    print("Action: Select the first coach from the matching search results.")
    details_source = coach_details.open_top_coach(1)
    selected_coach = coach_details.selected_coach_name
    assert coach_details.DETAILS_HEADING.casefold() in details_source.casefold(), (
        "Selecting the first result did not open Coach Details"
    )
    assert selected_coach.casefold() in details_source.casefold(), (
        f"Coach Details did not show the selected coach {selected_coach!r}"
    )
    print(f"Working: Coach Details opened for first result {selected_coach}.")

    with pytest.raises(ValueError, match="action must be 'accept' or 'reject'"):
        coach_details.perform_student_request_action("approve")
    with pytest.raises(ValueError, match="reply_text must not be empty"):
        coach_details.submit_review_reply("   ")

    tab_names = coach_details.available_details_tabs()
    assert tab_names, "Coach Details did not expose any selectable tabs"
    print("Action: Visit each Coach Details tab and scroll its content top to bottom.")
    for tab_name in tab_names:
        coach_details.open_details_tab(tab_name)
        top_gestures = coach_details.scroll_details_tab_to_edge("up")
        top_source = driver.page_source
        if tab_name.casefold() == "overview":
            assert selected_coach.casefold() in top_source.casefold(), (
                "Overview did not show the selected coach at the top"
            )

        bottom_gestures = coach_details.scroll_details_tab_to_edge("down")
        print(
            f"Working: {tab_name} selected; reached top in {top_gestures} gesture(s) "
            f"and bottom in {bottom_gestures} gesture(s)."
        )

    print("Action: Check student availability before running student actions.")
    if "Students" not in tab_names:
        print("Skipped: This Coach Details profile has no Students tab.")
    else:
        coach_details.open_details_tab("Students")
        student_counts = coach_details.student_record_counts()
        if student_counts is None:
            print("Skipped: Student record counts are not exposed by this profile.")
        else:
            print(
                "Student records: enrolled={enrolled}, requests={requests}".format(
                    **student_counts
                )
            )
            if student_counts["enrolled"] == 0 and student_counts["requests"] == 0:
                print("Skipped: No students or pending requests are available.")
            elif student_counts["requests"] == 0:
                print("Skipped: Students exist, but there are no pending requests to accept/reject.")
            else:
                request_tab = (
                    AppiumBy.XPATH,
                    "//*[@clickable='true' and "
                    "(contains(@content-desc,'Requests (') or contains(@text,'Requests ('))]",
                )
                request_tabs = driver.find_elements(*request_tab)
                if request_tabs:
                    request_tabs[0].click()
                clickable_labels = coach_details.visible_clickable_labels()
                has_accept = any("accept" in label.casefold() for label in clickable_labels)
                has_reject = any(
                    any(term in label.casefold() for term in ("reject", "decline"))
                    for label in clickable_labels
                )
                if not has_accept and not has_reject:
                    raise AssertionError(
                        "Pending requests exist, but no Accept or Reject action is visible"
                    )
                if has_accept:
                    print("Action: Accept one pending student request.")
                    remaining_requests = coach_details.perform_student_request_action("accept")
                    print(
                        "Working: Accept reduced pending requests to "
                        f"{remaining_requests}."
                    )
                else:
                    remaining_requests = student_counts["requests"]
                    print("Skipped: No Accept action is available for these requests.")
                if has_reject and remaining_requests > 0:
                    print("Action: Reject one remaining pending student request.")
                    remaining_requests = coach_details.perform_student_request_action("reject")
                    print(
                        "Working: Reject reduced pending requests to "
                        f"{remaining_requests}."
                    )
                elif has_reject:
                    print(
                        "Skipped: No separate pending request remains for the Reject flow."
                    )
                else:
                    print("Skipped: No Reject action is available for these requests.")

    print("Action: Check review availability before running reply tests.")
    if "Reviews" not in tab_names:
        print("Skipped: This Coach Details profile has no Reviews tab.")
    else:
        coach_details.open_details_tab("Reviews")
        available_reviews = coach_details.review_count()
        if available_reviews == 0:
            print("Skipped: No reviews are available for reply testing.")
        elif available_reviews is None:
            print("Skipped: Review availability could not be determined from the hierarchy.")
        else:
            if not coach_details.has_visible_action("reply"):
                raise AssertionError(
                    f"{available_reviews} review(s) are visible, but no Reply action is available"
                )
            reply_text = os.getenv(
                "SPORTZDOM_COACH_REVIEW_REPLY_TEXT",
                "Thank you for sharing your feedback.",
            ).strip()
            if reply_text.casefold() in driver.page_source.casefold():
                print(
                    "Working: The configured reply is already present; avoiding a duplicate reply."
                )
            else:
                print("Action: Open Reply to Review and check empty-reply validation.")
                coach_details.open_review_reply_editor()
                with pytest.raises(ValueError, match="reply_text must not be empty"):
                    coach_details.submit_review_reply("   ")
                print("Working: Empty reply text was rejected before submission.")
                print("Action: Submit the configured review reply.")
                submitted_source = coach_details.submit_review_reply(reply_text)
                assert reply_text.casefold() in submitted_source.casefold(), (
                    "Submitted reply was not visible after the reply action"
                )
                print("Working: Review reply text was displayed after submission.")

    print("Action: Revisit every Coach Details tab and verify selected state/content.")
    for tab_name in tab_names:
        coach_details.open_details_tab(tab_name)
        coach_details.scroll_details_tab_to_edge("up")
        source = driver.page_source
        if tab_name.casefold() == "overview":
            assert selected_coach.casefold() in source.casefold(), (
                "Overview data was inconsistent when revisited"
            )
        print(f"Working: {tab_name} reselected successfully.")

    print("Action: Open Manage training and verify the Coach Training Form.")
    manage_training = driver.find_elements(*CoachDetailsPage.MANAGE_TRAINING_BUTTON)
    assert any(button.is_displayed() for button in manage_training), (
        "The selected coach profile did not show the required Manage training action"
    )
    coach_details.open_manage_training()
    training_form = CoachTrainingFormPage(driver)
    training_source = training_form.assert_loaded()
    assert "HandBall" in training_source, (
        "The selected coach's profile sport was not populated in the training form"
    )
    print("Working: Coach Training Form opened with its required sections and controls.")

    print("Action: Scroll the untouched training form to its bottom.")
    empty_form_bottom_gestures = training_form.scroll_to_edge("down")
    print(
        "Working: Reached the bottom before empty submission after "
        f"{empty_form_bottom_gestures} gesture(s)."
    )

    print("Action: Click Create training series without entering any form details.")
    validation_source = training_form.submit_empty()
    assert "fields still need your attention" in validation_source.casefold(), (
        "Empty form submission did not show required-field validation"
    )
    print("Working: Empty submission stayed on the form and showed validation.")

    print("Action: Scroll back to the top before filling the form.")
    top_gestures = training_form.scroll_to_edge("up")
    print(f"Working: Returned to the form top after {top_gestures} gesture(s).")

    training_title = f"Automation Coach Training {uuid4().hex[:8]}"
    training_description = (
        "Automated positive-flow training series for form validation."
    )
    print("Action: Enter valid Basics and audience values.")
    training_form.scroll_to_edge("up")
    training_form.fill_section_inputs(
        "Basics", (training_title, training_description)
    )
    skill_level = training_form.select_skill_level("Beginner")
    assert skill_level in ("Beginner", "Intermediate", "Advanced"), (
        f"Unexpected skill level selected: {skill_level!r}"
    )
    print(f"Working: Training skill level selected as {skill_level}.")
    training_form.select_option("8-12")
    training_form.select_option("Male")

    print("Action: Set valid schedule and location values.")
    training_form.select_option("Group")
    training_form.select_option("Mon")
    print("Action: Scroll down until the training City and State fields are visible.")
    training_form.scroll_to_training_location_fields()
    training_form.set_time("Starts", 5, 0, "PM")
    training_form.set_time("Ends", 6, 0, "PM")
    print("Action: Enter the maximum students count.")
    training_form.fill_section_inputs("Schedule", ("10",))
    print("Action: Enter institute/ground name, address, city, and state.")
    training_form.fill_section_inputs(
        "Location & fee",
        (
            "Automation Test Ground",
            "1 Automation Test Road",
            "Kurnool",
            "Andhra Pradesh",
        ),
    )
    print("Action: Scroll to the bottom and enter the monthly fee.")
    training_form.scroll_to_edge("down")
    fee_section_source = driver.page_source
    assert "Monthly fee" in fee_section_source, (
        "Monthly fee control was not visible after scrolling to the form bottom"
    )
    training_form.fill_section_inputs("Location & fee", ("0",), start_index=4)
    print("Action: Submit the valid training series.")
    submitted_source = training_form.submit_valid()
    assert "fields still need your attention" not in submitted_source.casefold(), (
        "Valid training data was rejected: "
        + submitted_source[-1000:]
    )
    assert training_title.casefold() in driver.page_source.casefold() or not training_form.is_visible(), (
        f"Training series {training_title!r} was not confirmed after submission "
        f"for {selected_coach!r}"
    )
    print("Working: Valid training form submission advanced without validation errors.")

    if not training_form.is_visible():
        print("Action: Return to Coach Details and reopen Manage training for final coverage.")
        driver.back()
        coach_details.wait.until(
            lambda active_driver: coach_details.DETAILS_HEADING.casefold()
            in active_driver.page_source.casefold()
        )
        coach_details.open_manage_training()
        training_form.assert_loaded()

    print("Action: Scroll Coach Training Form to its bottom and verify all sections.")
    bottom_gestures = training_form.scroll_to_edge("down")
    bottom_source = driver.page_source
    for section in ("Schedule", "Location & fee", "Create training series"):
        assert training_form.hierarchy_contains_text(bottom_source, section), (
            f"Coach Training Form bottom view did not expose {section!r}"
        )
    print(
        "Working: Coach Training Form bottom reached after "
        f"{bottom_gestures} gesture(s); Schedule and Location & fee are visible."
    )

    final_session_url = f"{settings.APPIUM_URL.rstrip('/')}/session/{driver.session_id}"
    print(f"Session URL after Coach Training Form: {final_session_url}")
    assert driver.session_id == session_id, "The Appium session changed during the flow"
    assert final_session_url == session_url, "Session URL changed during the flow"
