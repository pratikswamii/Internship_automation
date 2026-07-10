from appium import webdriver
from appium.options.android import UiAutomator2Options

from config.config import (
    PLATFORM_NAME,
    AUTOMATION_NAME,
    DEVICE_NAME
)


class DriverFactory:

    @staticmethod
    def get_driver():

        options = UiAutomator2Options()

        # ===== Device Config =====
        options.platform_name = PLATFORM_NAME
        options.automation_name = AUTOMATION_NAME
        options.device_name = DEVICE_NAME

        # ===== App Config =====
        options.app_package = "com.jio.home"

        options.app_activity = (
            "com.jio.home.cleanarchitecture.common.screen."
            "JioHomeLaunchActivity"
        )

        # ===== Session Config =====
        options.no_reset = True
        options.new_command_timeout = 300
        options.auto_grant_permissions = True

        driver = webdriver.Remote(
            "http://127.0.0.1:4723",
            options=options
        )

        return driver