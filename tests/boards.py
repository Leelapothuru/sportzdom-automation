from pages.boards_page import BoardsPage


def test_boards_scrolls_to_bottom_and_back_to_top(driver):
    boards_page = BoardsPage(driver)
    boards_page.run_automation_flow()
