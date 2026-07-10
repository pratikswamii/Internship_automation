from time import sleep

import allure

from core.base_test import BaseTest

from config.config import FrameworkConfig

from utils.network_utils import (
    NetworkUtils
)

from utils.test_case import (
    tc
)

from pages.APP.app_launch_page import (
    AppLaunchPage
)



@allure.feature(
    "Application Launch"
)
class TestApplicationLaunch(
    BaseTest
):

    @tc(
        "TC-0010",
        "Verify application launch behavior when internet is OFF after installation"
    )
    def test_TC_0010_verify_application_launch_behavior_when_internet_is_off(
            self
    ):

        NetworkUtils.disable_wifi()
        sleep(10)

        self.driver.activate_app(
            FrameworkConfig.APP_PACKAGE
        )

        app_launch_page = AppLaunchPage(
            self.driver
        )

        app_launch_page.verify_offline_state()

        self.driver.terminate_app(
            FrameworkConfig.APP_PACKAGE
        )

    @tc(
        "TC-0008",
        "Verify Jio Home App access using WiFi connectivity"
    )
    def test_TC_0008_verify_jio_home_app_access_using_wifi_connectivity(
            self
    ):
        sleep(10)
        NetworkUtils.enable_wifi()
        sleep(10)

        print(
            "TC-0008 - Verify Jio Home App "
            "access using WiFi connectivity"
        )

        self.driver.activate_app(
            FrameworkConfig.APP_PACKAGE
        )

        self.driver.terminate_app(
            FrameworkConfig.APP_PACKAGE
        )