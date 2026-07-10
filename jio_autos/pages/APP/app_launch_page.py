from core.base_page import BasePage

from locators.APP.app_launch_locators import (
    AppLaunchLocators
)


class AppLaunchPage(BasePage):

    def verify_offline_state(self):

        assert self.is_visible(
            AppLaunchLocators.NO_INTERNET_MESSAGE,
            timeout=10
        ), (
            "No internet connection message "
            "is not displayed"
        )

        assert self.is_visible(
            AppLaunchLocators.RETRY_BUTTON,
            timeout=10
        ), (
            "Retry button is not displayed"
        )