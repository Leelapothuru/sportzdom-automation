import pytest

from pages.officials_page import OfficialsPage
from utils.officials_texts import OfficialsTexts as Texts


@pytest.mark.destructive
def test_open_referees_from_menu(driver) -> None:
    officials = OfficialsPage(driver)
    officials.open_referees_from_menu()
    assert officials.is_referees_page_displayed(), (
        Texts.REFEREES_PAGE_NOT_DISPLAYED
    )

    sport_names = officials.available_sports()
    assert sport_names[0] == Texts.ARCHERY, Texts.ARCHERY_NOT_FIRST
    selected_sports = officials.select_sports_in_order(sport_names)
    assert set(sport_names).issubset(selected_sports), (
        Texts.SPORT_SELECTION_INCOMPLETE
    )

    officials.clear_all_filters_if_present()
    location_names = officials.available_locations()
    assert location_names, Texts.NO_LOCATIONS_FOUND
    selected_locations = officials.select_locations_in_order(location_names)
    assert set(location_names).issubset(
        selected_locations
    ), Texts.LOCATION_SELECTION_INCOMPLETE

    officials.clear_all_filters()
    officials.select_filters(
        Texts.BADMINTON,
        Texts.ANDHRA_PRADESH,
        Texts.MALE,
    )
    officials.scroll_filter_results("down", 3)
    officials.select_gender_option(Texts.MALE)
    officials.select_gender_option(Texts.FEMALE)
    officials.clear_all_filters()

    referee_description = officials.open_first_visible_referee()
    assert referee_description, Texts.REFEREE_CARD_NOT_OPENED
    officials.scroll_referee_details()
    officials.open_reviews_tab()
    officials.write_review_if_available()
    officials.open_gallery_tab()
    officials.open_about_tab()
    officials.go_back()
