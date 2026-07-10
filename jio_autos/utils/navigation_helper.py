from appium.webdriver.common.appiumby import (
    AppiumBy
)

from utils.logger import get_logger


logger = get_logger(__name__)


class NavigationHelper:

    # =====================================================
    # HOME TAB LOCATOR
    # =====================================================

    HOME_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Home"
    )

    # =====================================================
    # RETURN TO HOME PAGE
    # =====================================================

    @staticmethod
    def return_to_home_page(
            page
    ):

        max_attempts = 5

        for _ in range(max_attempts):

            # ==========================================
            # HOME TAB FOUND
            # ==========================================

            home_elements = (
                page.driver.find_elements(
                    *NavigationHelper
                    .HOME_TAB
                )
            )

            if home_elements:

                try:

                    home_elements[0].click()

                    page.sleep(3)

                    logger.info(
                        "Returned to JioHome "
                        "Home page"
                    )

                    return

                except Exception:

                    pass

            # ==========================================
            # PRESS BACK
            # ==========================================

            try:

                page.driver.back()

                page.sleep(2)

            except Exception:

                pass

        raise Exception(
            "Unable to return "
            "to Home page"
        )