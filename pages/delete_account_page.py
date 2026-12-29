import os
import tempfile

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.support import expected_conditions as EC

from pages.My_matches_page import MyMatchesPage
from utils.delete_account_texts import DeleteAccountTexts as Texts
from utils.waits import wait_until


class DeleteAccountPage:
    DELETE_ACCOUNT_LOCATOR = (
        AppiumBy.XPATH,
        '//android.view.View[@content-desc="{}"]'.format(
            Texts.DELETE_ACCOUNT,
        ),
    )
    CONFIRM_LOCATOR = (AppiumBy.ACCESSIBILITY_ID, Texts.CONFIRM)
    OK_LOCATOR = (AppiumBy.ACCESSIBILITY_ID, Texts.OK)

    MAX_DRAWER_SCROLL_GESTURES = 40
    DRAWER_SCROLL_LEFT_RATIO = 0.02
    DRAWER_SCROLL_TOP_RATIO = 0.07
    DRAWER_SCROLL_WIDTH_RATIO = 0.62
    DRAWER_SCROLL_HEIGHT_RATIO = 0.80
    PROFILE_DRAWER_SCREENSHOT = os.path.join(
        tempfile.gettempdir(),
        "sportzdom_profile_drawer.png",
    )

    def __init__(self, driver):
        self.driver = driver
        self.my_matches_page = MyMatchesPage(driver)

    def delete_account(self) -> None:
        try:
            self._close_existing_profile_drawer()
            self._open_profile_drawer()
            self._scroll_profile_drawer_to_bottom()
            self._open_delete_account_confirmation()
            self._confirm_deletion()
            self._dismiss_deletion_popup()
        except (
            AssertionError,
            RuntimeError,
            StaleElementReferenceException,
            TimeoutException,
        ) as error:
            print(Texts.WORKFLOW_FAILED.format(error))
            raise

    def _close_existing_profile_drawer(self) -> None:
        existing_drawer_item = (
            self.my_matches_page._first_visible_button_by_position(
                self.my_matches_page.MY_MATCHES_LOCATOR,
            )
        )
        if not existing_drawer_item:
            return

        wait_until(
            self.driver,
            EC.visibility_of(existing_drawer_item),
        )
        drawer_page_source = self.driver.page_source
        self.driver.press_keycode(4)
        wait_until(
            self.driver,
            lambda current_driver: (
                current_driver.page_source != drawer_page_source
                and not self.my_matches_page._first_visible_button_by_position(
                    self.my_matches_page.MY_MATCHES_LOCATOR,
                )
            ),
        )
        print(Texts.DRAWER_CLOSED_FROM_PREVIOUS_RUN)

    def _open_profile_drawer(self) -> None:
        profile_control = wait_until(
            self.driver,
            self.my_matches_page._profile_control_at_home_position,
        )
        wait_until(
            self.driver,
            EC.visibility_of(profile_control),
        )
        profile_bounds = profile_control.rect
        print(
            Texts.PROFILE_CONTROL_FOUND.format(
                profile_bounds["x"],
                profile_bounds["y"],
            )
        )

        home_page_source = self.driver.page_source
        wait_until(
            self.driver,
            EC.element_to_be_clickable(profile_control),
        ).click()
        print(Texts.DRAWER_OPENED)

        if not self.driver.get_screenshot_as_file(
            self.PROFILE_DRAWER_SCREENSHOT,
        ):
            raise RuntimeError(Texts.SCREENSHOT_CAPTURE_FAILED)
        print(
            Texts.SCREENSHOT_CAPTURED.format(
                self.PROFILE_DRAWER_SCREENSHOT,
            )
        )
        wait_until(
            self.driver,
            lambda current_driver: (
                current_driver.page_source != home_page_source
            ),
        )

    def _scroll_profile_drawer(self) -> bool:
        window = self.driver.get_window_size()
        return self.driver.execute_script(
            "mobile: scrollGesture",
            {
                "left": int(
                    window["width"] * self.DRAWER_SCROLL_LEFT_RATIO,
                ),
                "top": int(
                    window["height"] * self.DRAWER_SCROLL_TOP_RATIO,
                ),
                "width": int(
                    window["width"] * self.DRAWER_SCROLL_WIDTH_RATIO,
                ),
                "height": int(
                    window["height"] * self.DRAWER_SCROLL_HEIGHT_RATIO,
                ),
                "direction": "down",
                "percent": 0.75,
            },
        )

    def _scroll_profile_drawer_to_bottom(self) -> None:
        for scroll_number in range(
            1,
            self.MAX_DRAWER_SCROLL_GESTURES + 1,
        ):
            wait_until(
                self.driver,
                EC.visibility_of_element_located(
                    self.my_matches_page.MY_MATCHES_LOCATOR,
                ),
            )
            if not self._scroll_profile_drawer():
                print(
                    Texts.DRAWER_BOTTOM_REACHED.format(
                        scroll_number - 1,
                    )
                )
                break
            print(
                Texts.DRAWER_SCROLLED.format(
                    scroll_number,
                    self.MAX_DRAWER_SCROLL_GESTURES,
                )
            )
        else:
            raise TimeoutException(
                Texts.DRAWER_DID_NOT_REACH_BOTTOM.format(
                    self.MAX_DRAWER_SCROLL_GESTURES,
                )
            )

    def _open_delete_account_confirmation(self) -> None:
        drawer_page_source = self.driver.page_source
        delete_account = wait_until(
            self.driver,
            lambda current_driver: (
                self.my_matches_page._first_visible_button_by_position(
                    self.DELETE_ACCOUNT_LOCATOR,
                )
            ),
        )
        wait_until(
            self.driver,
            EC.visibility_of(delete_account),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(delete_account),
        ).click()
        print(Texts.DELETE_ACCOUNT_SCREEN_OPENED)
        wait_until(
            self.driver,
            lambda current_driver: (
                current_driver.page_source != drawer_page_source
            ),
        )

    def _confirm_deletion(self) -> None:
        confirm_button = wait_until(
            self.driver,
            EC.visibility_of_element_located(self.CONFIRM_LOCATOR),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(confirm_button),
        ).click()
        print(Texts.DELETION_CONFIRMED)

    def _dismiss_deletion_popup(self) -> None:
        ok_button = wait_until(
            self.driver,
            EC.visibility_of_element_located(self.OK_LOCATOR),
        )
        wait_until(
            self.driver,
            EC.element_to_be_clickable(ok_button),
        ).click()
        print(Texts.DELETION_POPUP_DISMISSED)
