from core.base_page import (
    BasePage
)

from locators.APP.app_settings_locators import (
    AppSettingsLocators
)

from utils.app_settings_utils import (
    AppSettingsUtils
)


class AppSettingsPage(
    BasePage
):

    def open_app_info(
            self
    ):

        AppSettingsUtils.open_app_info()

    def open_storage_settings(
            self
    ):

        self.click(
            AppSettingsLocators
            .STORAGE_OPTION
        )

    def clear_app_data(self):
        before_value = (
            self.get_data_usage()
        )

        self.click(
            AppSettingsLocators
            .CLEAR_DATA_BUTTON
        )

        assert self.is_visible(
            AppSettingsLocators
            .CONFIRM_CLEAR_DATA_BUTTON,
            timeout=5
        ), (
            "Clear data confirmation "
            "popup not displayed"
        )

        self.click(
            AppSettingsLocators
            .CONFIRM_CLEAR_DATA_BUTTON
        )

        self.wait_until(
            lambda:
            self.get_data_usage()
            != before_value,
            timeout=20
        )

        after_value = (
            self.get_data_usage()
        )

        assert (
                before_value
                != after_value
        ), (
            "Application data "
            "was not cleared"
        )

    def clear_app_cache(self):
        before_value = (
            self.get_cache_usage()
        )

        self.click(
            AppSettingsLocators
            .CLEAR_CACHE_BUTTON
        )

        self.wait_until(
            lambda:
            self.get_cache_usage()
            != before_value,
            timeout=20
        )

        after_value = (
            self.get_cache_usage()
        )

        assert (
                before_value
                != after_value
        ), (
            "Application cache "
            "was not cleared"
        )

    def return_to_home_screen(
            self
    ):

        self.driver.press_keycode(
            3
        )

    def get_data_usage(self):
        return self.get_text(
            AppSettingsLocators
            .DATA_USAGE_VALUE
        )

    def get_cache_usage(self):
        return self.get_text(
            AppSettingsLocators
            .CACHE_USAGE_VALUE
        )