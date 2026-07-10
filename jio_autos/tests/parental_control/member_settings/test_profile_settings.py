from time import sleep

import pytest
import allure
from utils.logger import get_logger

from pages.parental_control.profile_settings_page import (
    ProfileSettingsPage
)

from pages.parental_control.block_internet_page import (
    BlockInternetPage
)

from pages.parental_control.block_content_page import (
    BlockContentPage
)
from utils.test_case import tc


@pytest.mark.control
@allure.feature("Parental Control")
class TestParentalControl:

    # =====================================================
    # PAUSE INTERNET
    # =====================================================
    @tc(
        "TC-0018",
        "Verify pause internet functionality for a profile"
    )
    def test_TC_0018_verify_pause_internet_functionality_for_profile(
            self,
            driver
    ):

        get_logger("TC-5412: Pause Internet")

        page = ProfileSettingsPage(
            driver
        )

        page.pause_internet(
            member_name="Pratik"
        )

    @tc(
        "TC-0018",
        "Verify unpause internet functionality for a profile"
    )
    def test_TC_0018_verify_unpause_internet_functionality_for_profile(
            self,
            driver
    ):
        page = ProfileSettingsPage(
            driver
        )

        page.resume_internet(
            member_name="Pratik"
        )


    # =====================================================
    # BLOCK INTERNET
    # =====================================================

    @tc(
        "TC-0019",
        "Verify creation of internet block schedule"
    )

    def test_TC_0019_verify_creation_of_internet_block_schedule(
            self,
            driver
    ):

        page = BlockInternetPage(
            driver
        )

        page.return_to_home_page_safely()

        page.create_block_internet_schedule(

            member_name="Pratik",

            schedule_name="Sleep_Blocks1",

            duration_type="custom",

            all_days=True,

            days=[
                "S",
                "M",
                "W",
                "F"
            ]
        )

     # edit and delete schedule
    @tc(
        "TC-0020",
        "Verify schedule name can be edited"
    )
    def test_TC_0020_verify_schedule_name_can_be_edited(
            self,
            driver
    ):
        page = BlockInternetPage(driver)

        page.edit_schedule_name(

            member_name="Pratik",

            schedule_name="Sleep_Blocks",

            new_name="Sleep_Blocks_Updated"
        )

    @tc(
        "TC-0021",
        "Verify schedule duration can be edited"
    )
    def test_TC_0021_verify_schedule_duration_can_be_edited(
            self,
            driver
    ):
        page = BlockInternetPage(driver)

        page.edit_schedule_duration(

            member_name="Pratik",

            schedule_name="Sleep_Blocks_Updated",

            duration_type="custom",

            days=[
                "Monday",
                "Wednesday",
                "Friday"
            ]







        )



    @tc(
        "TC-0022",
        "Verify schedule can be deleted"
    )
    def test_TC_0022_verify_schedule_can_be_deleted(
            self,
            driver
    ):
        page = BlockInternetPage(driver)

        page.delete_schedule(

            member_name="Pratik",

            schedule_name="Sleep_Blocks_Updated"
        )






    # =====================================================
    # BLOCK CONTENT
    # =====================================================


    @tc(
        "TC-0023",
        "Verify blocking of applications under content control"
    )
    def test_TC_0023_verify_blocking_of_applications_under_content_control(
            self,
            driver
    ):
        page = BlockContentPage(driver)

        page.block_content(

            member_name="Pratik",

            apps=[
                "YouTube",
                "Instagram",
                "Spotify",
                "Netflix",
                "Roblox",
                "ALTT"
            ]
        )
    @tc(
        "TC-0029",
        "Verify default blocked content categories for Kid profile"
    )
    def test_TC_0029_verify_default_content_categories_for_kid_profile(
            self,
            driver
    ):
        page = BlockContentPage(driver)

        page.block_content(

            member_name="Aarav",

            apps=[
                "Telegram",
                "AJIO",
                "Reddit",
                "Netflix",
                "Facebook"

            ]
        )

    @tc(
        "TC-0030",
        "Verify default blocked content categories for Adult profile"
    )
    def test_TC_0030_verify_blocked_content_categories_for_Adult_profiles(
            self,
            driver
    ):
        page = BlockContentPage(driver)

        page.block_content(

            member_name="Rohit",

            apps=[
                "YouTube",
                "Instagram",
                "Spotify",
                "Netflix",
                "Roblox",
                "ALTT"
            ]
        )

    @tc(
        "TC-0024",
        "Verify unblocking of applications under content control"
    )
    def test_TC_0024_verify_unblocking_of_applications_under_content_control(
            self,
            driver
    ):
        page = BlockContentPage(
            driver
        )

        page.unblock_content_apps(

            member_name="Pratik",

            apps=[
                "YouTube",
                "Instagram",
                "Spotify",
                "Netflix",
                "Roblox",
                "ALTI"
            ]
        )


    @tc(
        "TC-0025",
        "Verify blocking of websites under content control"
    )
    def test_TC_0025_verify_blocking_of_websites_under_content_control(
            self,
            driver
    ):
        page = BlockContentPage(driver)

        page.block_content(

            member_name="Pratik",

            websites=[
                "google.com",
                "facebook.com"
            ]
        )



    @tc(
        "TC-0025",
        "Verify deletion of blocked websites under content control"
    )
    def test_TC_0025_verify_deletion_of_blocked_websites_under_content_control(
            self,
            driver
    ):
        page = BlockContentPage(
            driver
        )

        page.unblock_content_websites(

            member_name="Pratik"
        )

    @tc(
        "TC-0026",
        "Verify deletion of blacklisted URLs"
    )
    def test_TC_0026_verify_deletion_of_blacklisted_urls(
            self,
            driver
    ):
        page = BlockContentPage(
            driver
        )

        page.unblock_content_websites(

            member_name="Pratik"
        )