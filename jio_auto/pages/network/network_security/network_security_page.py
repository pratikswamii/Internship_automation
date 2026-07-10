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

            print(
                "Network Security Enabled"
            )

        else:

            print(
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

            print(
                "Disable button clicked"
            )

            self.sleep(3)

            print(
                "Network Security Disabled"
            )

        else:

            print(
                "Network Security already disabled"
            )

        self.return_to_home_page()

    def return_to_home_page(self):

        self.click(
            NetworkSecurityLocators
            .HOME_TAB
        )

        self.sleep(2)

        print(
            "Returned to Home Page"
        )