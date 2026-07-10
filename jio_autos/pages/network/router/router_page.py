from core.base_page import BasePage

from locators.network.network_home_locators import (
    NetworkHomeLocators
)

from locators.network.router.router_locators import (
    RouterLocators
)


class RouterPage(BasePage):

    # =====================================================
    # OPEN NETWORK PAGE
    # =====================================================

    def open_network_page(self):

        self.click(
            NetworkHomeLocators.NETWORK_TAB
        )

        self.sleep(3)

        self.logger.info("Opened Network page")

    # =====================================================
    # OPEN JIO ROUTER
    # =====================================================

    def open_jio_router(self):

        self.click(
            NetworkHomeLocators.JIO_ROUTER_TILE
        )

        self.sleep(3)

        self.logger.info("Opened Jio Router")

    # =====================================================
    # VERIFY DEVICE DETAILS
    # =====================================================

    def review_device_details(self):

        elements = self.driver.find_elements(
            *RouterLocators.ROUTER_TITLE
        )

        assert elements, (
            "Device details screen not opened"
        )

        self.logger.info(
            "Reviewed Device Details"
        )

        self.sleep(3)

    # =====================================================
    # RETURN TO NETWORK PAGE
    # =====================================================

    def return_to_network_homepage(self):

        self.driver.back()

        self.sleep(3)

        self.logger.info(
            "Returned to Network home_navigation"
        )

    # =====================================================
    # RETURN TO JIOHOME PAGE
    # =====================================================

    def return_to_jiohome_homepage(self):
        self.click(
            NetworkHomeLocators.HOME_TAB
        )

        self.sleep(3)

        self.logger.info(
            "Returned to JioHome home_navigation"
        )