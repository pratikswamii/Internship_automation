import pytest

from pages.parental_control.profile_settings_page import (
    ProfileSettingsPage
)

from pages.parental_control.block_internet_page import (
    BlockInternetPage
)

from pages.parental_control.block_content_page import (
    BlockContentPage
)


@pytest.mark.parental_control
@pytest.mark.profile_settings
class TestProfileSettings:

    # =====================================================
    # PAUSE INTERNET
    # =====================================================

    def test_pause_internet(
            self,
            driver
    ):

        page = ProfileSettingsPage(
            driver
        )

        page.pause_internet(
            member_name="Jio"
        )

    # =====================================================
    # RESUME INTERNET
    # =====================================================

    def test_resume_internet(
            self,
            driver
    ):

        page = ProfileSettingsPage(
            driver
        )

        page.resume_internet(
            member_name="Jio"
        )

    # =====================================================
    # BLOCK INTERNET SCHEDULE
    # =====================================================

    def test_block_internet_schedule(
            self,
            driver
    ):

        page = BlockInternetPage(
            driver
        )

        page.create_block_internet_schedule(

            member_name="Jio",

            schedule_name=
            "schedule2",

            duration_type=
            "Custom",

            all_days=False,

            days=[
                "S",
                "M",
                "W",
                "F"
            ]
        )

    # =====================================================
    # BLOCK ONLY APPS
    # =====================================================

    def test_block_apps_only(
            self,
            driver
    ):

        page = BlockContentPage(
            driver
        )

        page.block_content(

            member_name="Jio",

            apps=[
                "Netflix",

            ]
        )

    # =====================================================
    # BLOCK ONLY WEBSITES
    # =====================================================

    def test_block_websites_only(
            self,
            driver
    ):

        page = BlockContentPage(
            driver
        )

        page.block_content(

            member_name="Sreekar",

            websites=[
                "google.com",
                "facebook.com"
            ]
        )

    # =====================================================
    # BLOCK APPS + WEBSITES
    # =====================================================

    def test_block_apps_and_websites(
            self,
            driver
    ):

        page = BlockContentPage(
            driver
        )

        page.block_content(

            member_name="Jio",

            apps=[
                "YouTube",
                "Blinkit",
                "Spotify",
                "JioHotstar",
                "SonyLiv"

            ],

            websites=[
                "cricbuzz.com",
                "facebook.com",
                "bbc.com"
            ]
        )