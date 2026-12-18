from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.support import expected_conditions as EC

from pages.my_favoutite_page import MyFavoutitePage
from utils.my_favoutite_texts import MyFavoutiteTexts as Texts
from utils.waits import wait_until


def _select_running_sport(favourites_page) -> None:
    print("Clicking Badminton using its Accessibility ID.")
    try:
        wait_until(
            favourites_page.driver,
            EC.element_to_be_clickable(favourites_page.BADMINTON),
        ).click()
    except WebDriverException as error:
        raise RuntimeError("Failed to click the Badminton sport.") from error

    print("Scrolling gradually until Running becomes visible.")
    try:
        favourites_page._scroll_until_visible(favourites_page.RUNNING)
    except TimeoutException as error:
        raise TimeoutException(Texts.RUNNING_NOT_VISIBLE) from error

    print("Waiting for Running to become visible and clickable.")
    try:
        running_sport = wait_until(
            favourites_page.driver,
            EC.element_to_be_clickable(favourites_page.RUNNING),
        )
        running_sport.click()
    except TimeoutException as error:
        raise TimeoutException(Texts.RUNNING_NOT_VISIBLE) from error
    except WebDriverException as error:
        raise RuntimeError("Failed to click the Running sport.") from error

    print("Running sport selected successfully.")


def _continue_after_running_selection(favourites_page) -> None:
    search_bar = wait_until(
        favourites_page.driver,
        lambda current_driver: favourites_page._visible_element(
            current_driver,
            favourites_page.SEARCH_BAR,
        ),
    )
    search_bar.click()
    search_bar.send_keys(Texts.SEARCH_TEXT)

    favourites_page.driver.execute_script(
        "mobile: performEditorAction",
        {"action": Texts.EDITOR_ACTION},
    )
    wait_until(
        favourites_page.driver,
        lambda current_driver: not current_driver.is_keyboard_shown(),
    )

    wait_until(
        favourites_page.driver,
        EC.element_to_be_clickable(favourites_page.FOOTBALL),
    ).click()

    wait_until(
        favourites_page.driver,
        EC.element_to_be_clickable(favourites_page.FAVOURITES_TAB),
    ).click()


def test_open_my_favourites(driver):
    favourites_page = MyFavoutitePage(driver)

    favourites_page.open_favourites_from_home()
    favourites_page.click_favourites_tab()
    favourites_page.process_favourite_sports()
    favourites_page.open_all_sports_tab()
    favourites_page.select_team_tab()

    favourites_page.process_category_tabs()
    favourites_page.process_category_tabs_left()

    favourites_page.scroll_to_edge("down")
    favourites_page.scroll_to_edge("up")

    _select_running_sport(favourites_page)
    _continue_after_running_selection(favourites_page)
