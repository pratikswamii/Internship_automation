from pages.network.network_home_page import (
    NetworkHomePage
)

from locators.network.network_security.network_security_locators import (
    NetworkSecurityLocators
)

class NetworkSecurityPage(
    NetworkHomePage
):

    def enable_network_security(self):

        self.open_network_tab()

        self.sleep(1)

        toggle = self.wait_for_element(
            NetworkSecurityLocators
            .NETWORK_SECURITY_TOGGLE
        )

        checked = str(
            toggle.get_attribute("checked")
        ).lower()

        # ====================================
        # ENABLE IF DISABLED
        # ====================================

        if checked == "false":

            toggle.click()

            self.sleep(3)

            self.logger.info(
                "Network Security Enabled"
            )

        else:

            self.logger.info(
                "Network Security already enabled"
            )

        self.return_to_home_page()

    def disable_network_security(self):

        self.open_network_tab()

        self.sleep(1)

        toggle = self.wait_for_element(
            NetworkSecurityLocators
            .NETWORK_SECURITY_TOGGLE
        )

        checked = str(
            toggle.get_attribute("checked")
        ).lower()

        # ====================================
        # DISABLE IF ENABLED
        # ====================================

        if checked == "true":

            toggle.click()

            self.sleep(1)

            self.click(
                NetworkSecurityLocators
                .DISABLE_BUTTON
            )

            self.logger.info(
                "Disable button clicked"
            )

            self.sleep(3)

            self.logger.info(
                "Network Security Disabled"
            )

        else:

            self.logger.info(
                "Network Security already disabled"
            )

        self.return_to_home_page()

    def return_to_home_page(self):

        self.click(
            NetworkSecurityLocators
            .HOME_TAB
        )

        self.sleep(2)

        self.logger.info(
            "Returned to Home Page"
        )