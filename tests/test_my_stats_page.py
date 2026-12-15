import pytest

from pages.my_stats_page import MyStatsPage


@pytest.mark.parametrize(
    ("certificate_name", "profile_name", "matches"),
    [
        ("SAI120 user120", "SAI120", True),
        ("User Name", "User Name", True),
        ("User Name Jr", "User Name", True),
        ("Username", "User", False),
        ("Another User", "User", False),
    ],
)
def test_certificate_name_matches_dynamic_profile_name(
    certificate_name, profile_name, matches
):
    assert MyStatsPage._certificate_name_matches(certificate_name, profile_name) is matches
