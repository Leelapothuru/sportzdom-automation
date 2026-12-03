import pytest
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.officials_page import OfficialsPage
from utils.officials_texts import OfficialsTexts as Texts


SCORERS_MENU_OPTION = (
    AppiumBy.XPATH,
    '//android.view.View[@content-desc="Scorers\nFind someone to keep score"]',
)


@pytest.mark.destructive
def test_open_scorers_from_menu(driver) -> None:
    officials = OfficialsPage(driver)
    wait = WebDriverWait(driver, OfficialsPage.DEFAULT_TIMEOUT)
    wait.until(EC.element_to_be_clickable(officials.MENU_BUTTON)).click()
    driver.execute_script(
        "mobile: swipeGesture",
        {
            "left": 40,
            "top": 500,
            "width": 1000,
            "height": 1400,
            "direction": "up",
            "percent": 0.16,
        },
    )
    wait.until(EC.element_to_be_clickable(SCORERS_MENU_OPTION)).click()
    wait.until(EC.presence_of_element_located(officials.SPORT_FILTER_CHIP))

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
