from core.base_page import BasePage

from locators.network.network_home_locators import (
    NetworkHomeLocators
)


class NetworkHomePage(BasePage):

    # =========================================================
    # OPEN NETWORK SCREEN
    # =========================================================

    def open_network_tab(self):
        self.ensure_on_home_page()
        self.click(
            NetworkHomeLocators.NETWORK_TAB
        )

        self.sleep(3)

        self.logger.info("Opened Network tab")

    # =========================================================
    # VERIFY NETWORK SCREEN
    # =========================================================

    def verify_network_screen(self):

        elements = self.driver.find_elements(
            *NetworkHomeLocators.JIO_ROUTER_TILE
        )

        assert elements, (
            "Network screen not loaded"
        )

        self.logger.info("Verified Network screen")

    # =========================================================
    # OPEN JIO ROUTER
    # =========================================================

    def open_jio_router(self):

        self.click(
            NetworkHomeLocators.JIO_ROUTER_TILE
        )

        self.sleep(2)

        self.logger.info("Opened Jio Router")

    # =========================================================
    # OPEN NETWORK SECURITY
    # =========================================================

    def open_network_security(self):

        self.click(
            NetworkHomeLocators.NETWORK_SECURITY_TILE
        )

        self.sleep(2)

        self.logger.info("Opened Network Security")

    # =========================================================
    # OPEN WIFI
    # =========================================================

    def open_wifi(self):

        self.click(
            NetworkHomeLocators.WIFI_TILE
        )

        self.sleep(2)

        self.logger.info("Opened WiFi")

    # =========================================================
    # OPEN SPEED TEST
    # =========================================================

    def open_speed_test(self):

        self.click(
            NetworkHomeLocators.SPEED_TEST_TILE
        )

        self.sleep(2)

        self.logger.info("Opened Speed Test")

    # =========================================================
    # OPEN DEVICES
    # =========================================================

    def open_devices(self):

        self.click(
            NetworkHomeLocators.DEVICES_TILE
        )

        self.sleep(2)

        self.logger.info("Opened Devices")

    # =========================================================
    # OPEN GUEST WIFI
    # =========================================================

    def open_guest_wifi(self):

        self.click(
            NetworkHomeLocators.GUEST_WIFI_TILE
        )

        self.sleep(2)

        self.logger.info("Opened Guest WiFi")

    # =========================================================
    # OPEN REBOOT
    # =========================================================

    def open_reboot(self):

        self.click(
            NetworkHomeLocators.REBOOT_TILE
        )

        self.sleep(2)

        self.logger.info("Opened Reboot")

    # =========================================================
    # OPEN RUN DIAGNOSTICS
    # =========================================================

    def open_run_diagnostics(self):

        self.click(
            NetworkHomeLocators.RUN_DIAGNOSTICS_TILE
        )

        self.sleep(2)

        self.logger.info("Opened Run Diagnostics")