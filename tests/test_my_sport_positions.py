"""Appium test flow for dynamically adding or updating a sport position."""

import pytest
from selenium.common.exceptions import InvalidSessionIdException
from selenium.webdriver.support.ui import WebDriverWait

from pages.my_sport_positions_page import MySportPositionsPage
from utils.driver_setup import get_driver

pytestmark = pytest.mark.incremental
FEATURE = "my_sport_positions"


@pytest.fixture(scope="module")
def my_sport_positions():
    """One Appium session shared by the ordered position-update steps."""
    session = get_driver()
    page = MySportPositionsPage(session)
    try:
        if page.home.login.app_state() != "signed_in":
            pytest.skip("Sign in to the app before running My Sport Positions.")
        page.home.go_to_home()
        yield page
    finally:
        try:
            session.quit()
        except InvalidSessionIdException:
            pass


class TestMySportPositions:
    def test_open_my_sport_positions_from_profile(self, my_sport_positions):
        print("Action: Open the profile drawer and tap My Sport Positions.")
        my_sport_positions.open_from_home_profile()

        assert my_sport_positions.is_present(MySportPositionsPage.BACK_BUTTON), (
            "My Sport Positions back button did not appear"
        )

    def test_back_arrow_returns_to_home(self, my_sport_positions):
        print("Action: Tap the My Sport Positions back arrow.")
        my_sport_positions.return_to_home()

        assert my_sport_positions.home.is_on_home(), "Back arrow did not return to Home"

    def test_reopen_my_sport_positions_from_profile(self, my_sport_positions):
        print("Action: Reopen the profile drawer and tap My Sport Positions.")
        my_sport_positions.open_from_home_profile()

        assert my_sport_positions.is_present(MySportPositionsPage.BACK_BUTTON), (
            "My Sport Positions did not reopen"
        )

    def test_add_or_update_positions_for_registered_sports(self, my_sport_positions):
        cards = my_sport_positions.registered_sport_cards()
        if not cards:
            pytest.skip("No registered teams/sports are shown on My Sport Positions.")

        processed = 0
        for card in cards:
            relevant_positions = my_sport_positions.relevant_positions(card.sport)
            if not relevant_positions:
                print(
                    f"Skip {card.sport}: no position map is configured. "
                    "Hockey and Rugby require their format environment variable."
                )
                continue

            print(f"Action: Open {card.sport} ({card.action}).")
            my_sport_positions.open_position_picker(card)
            positions = my_sport_positions.available_positions(
                sport=card.sport,
                current_position=card.current_position,
            )
            if not positions:
                print(f"Skip {card.sport}: picker has no new relevant position.")
                my_sport_positions.dismiss_position_picker()
                continue

            selected_position = positions[0]
            print(f"Action: Set {card.sport} position to {selected_position}.")
            my_sport_positions.select_position(selected_position)
            my_sport_positions.save_position()

            WebDriverWait(my_sport_positions.driver, 20).until(
                lambda _, sport=card.sport, expected=selected_position:
                my_sport_positions.current_position_for_sport(sport) == expected
            )
            assert my_sport_positions.current_position_for_sport(card.sport) == selected_position, (
                f"{card.sport} position was not updated to {selected_position}"
            )
            processed += 1

        assert processed, "No registered sport had a different relevant position available."
