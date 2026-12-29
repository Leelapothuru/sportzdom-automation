import random

from pages.Pages_my_teams import MyTeamsPage
from utils.my_teams_texts import MyTeamsTexts as Texts


def test_open_my_teams_create_team(driver) -> None:
    team_name = f"Devils football team {random.randint(1000, 9999)}"
    my_teams_page = MyTeamsPage(driver)
    my_teams_page.open_create_team_flow()
    my_teams_page.enter_team_name(team_name)
    my_teams_page.open_sport_selector()
    my_teams_page.select_football()
    my_teams_page.select_male_category()

    selected_player_count = my_teams_page.add_players_to_squad()
    assert selected_player_count == my_teams_page.PLAYERS_TO_ADD, (
        Texts.EXPECTED_FIVE_DIFFERENT_PLAYERS
    )

    my_teams_page.continue_to_review()
    my_teams_page.accept_team_conditions()
    my_teams_page.create_team()
    my_teams_page.open_my_teams_tab()
    my_teams_page.delete_falcons_team()
