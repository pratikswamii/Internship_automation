import time

from config.config import APP_PACKAGE
from utils.logger import get_logger

logger = get_logger(__name__)


class AppLauncher:

    @staticmethod
    def ensure_app_foreground(driver):

        current_package = driver.current_package

        logger.info(
            f"Foreground package: {current_package}"
        )

        if current_package == APP_PACKAGE:

            logger.info(
                "JioHome already foreground"
            )

            return True

        logger.warning(
            f"Expected {APP_PACKAGE} "
            f"but got {current_package}"
        )

        logger.info(
            f"Activating {APP_PACKAGE}"
        )

        driver.activate_app(APP_PACKAGE)

        time.sleep(5)

        current_package = driver.current_package

        logger.info(
            f"Package after activation: "
            f"{current_package}"
        )

        if current_package != APP_PACKAGE:

            raise RuntimeError(
                f"App launch verification failed. "
                f"Expected={APP_PACKAGE}, "
                f"Actual={current_package}"
            )

        return True