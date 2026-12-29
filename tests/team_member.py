import pytest

from pages.Team_member_page import TeamMemberPage


@pytest.mark.destructive
def test_open_my_teams_from_profile_drawer(driver) -> None:
    TeamMemberPage(driver).run_workflow()
