"""
Driver factory for creating Appium Android sessions.

Refactored to source ALL capabilities from the centralized config module
(single source of truth) instead of hardcoding them. The effective runtime
values are identical to the original implementation, so behaviour is
unchanged. Added structured logging around session creation.
"""

from appium import webdriver
from appium.options.android import UiAutomator2Options

from config.config import (
    PLATFORM_NAME,
    AUTOMATION_NAME,
    DEVICE_NAME,
    APP_PACKAGE,
    APP_ACTIVITY,
    NO_RESET,
    NEW_COMMAND_TIMEOUT,
    AUTO_GRANT_PERMISSIONS,
    APPIUM_SERVER_URL,
)
from utils.app_launcher import AppLauncher
from utils.logger import get_logger

logger = get_logger(__name__)


class DriverFactory:

    @staticmethod
    def get_driver():

        logger.info("Building UiAutomator2 driver options")

        options = UiAutomator2Options()

        # ===== Device Config =====
        options.platform_name = PLATFORM_NAME
        options.automation_name = AUTOMATION_NAME
        options.device_name = DEVICE_NAME

        # ===== App Config =====
        options.app_package = APP_PACKAGE
        options.app_activity = APP_ACTIVITY

        # ===== Session Config =====
        options.no_reset = NO_RESET
        options.new_command_timeout = NEW_COMMAND_TIMEOUT
        options.auto_grant_permissions = AUTO_GRANT_PERMISSIONS

        logger.info(
            f"Connecting to Appium at {APPIUM_SERVER_URL} | "
            f"package={APP_PACKAGE} activity={APP_ACTIVITY} device={DEVICE_NAME}"
        )

        try:
            driver = webdriver.Remote(
                APPIUM_SERVER_URL,
                options=options,
            )
        except Exception as exc:
            logger.exception(f"Failed to create Appium session: {exc}")
            raise

        logger.info(
            "Appium driver session created successfully"
        )

        try:

            logger.info(
                f"Current package: "
                f"{driver.current_package}"
            )

            logger.info(
                f"Current activity: "
                f"{driver.current_activity}"
            )

        except Exception as e:

            logger.warning(
                f"Unable to read package/activity: {e}"
            )

        try:

            AppLauncher.ensure_app_foreground(
                driver
            )

        except Exception as e:

            logger.exception(
                f"App verification failed: {e}"
            )

            raise

        logger.info(
            f"Verified package: "
            f"{driver.current_package}"
        )

        return driver
