import pytest

from pages.delete_account_page import DeleteAccountPage


@pytest.mark.destructive
def test_open_delete_account_page(driver) -> None:
    DeleteAccountPage(driver).delete_account()
