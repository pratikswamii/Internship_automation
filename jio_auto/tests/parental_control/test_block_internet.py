import allure

from core.base_test import (
    BaseTest
)

from pages.parental_control.block_internet_page import (
    BlockInternetPage
)


@allure.feature(
    "Block Internet"
)
class TestBlockInternet(
    BaseTest
):

    # =====================================================
    # CREATE BLOCK INTERNET SCHEDULE
    # =====================================================

    def test_create_block_internet_schedule(
            self
    ):

        page = (
            BlockInternetPage(
                self.driver
            )
        )

        page.return_to_home_page_safely()

        page.create_block_internet_schedule(

            member_name="Jio",

            schedule_name=
            "Sleep Blocks",

            duration_type=
            "custom",


            all_days=True,

            days=[
                "S",
                "M",
                "W",
                "F"
            ]
        )