import allure

from core.base_test import (
    BaseTest
)

from utils.test_case import (
    tc
)

from pages.APP.app_settings_page import (
    AppSettingsPage
)


@allure.feature(
    "Application Settings"
)
class TestApplicationSettings(
    BaseTest
):
    @tc(
        "TC-0007",
        "Validate clearing of application cache data"
    )
    def test_TC_0007_validate_clearing_application_cache_data(
            self
    ):
        settings_page = (
            AppSettingsPage(
                self.driver
            )
        )

        settings_page.open_app_info()

        settings_page.open_storage_settings()

        settings_page.clear_app_cache()

        settings_page.return_to_home_screen()


    @tc(
        "TC-0006",
        "Validate clearing of application storage data"
    )
    def test_TC_0006_validate_clearing_application_storage_data(
            self
    ):

        settings_page = (
            AppSettingsPage(
                self.driver
            )
        )

        settings_page.open_app_info()

        settings_page.open_storage_settings()

        settings_page.clear_app_data()

        settings_page.return_to_home_screen()

