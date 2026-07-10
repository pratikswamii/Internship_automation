from pages.network.network_home_page import (
    NetworkHomePage
)
from locators.network.WiFi.wifi_locators import (
    WiFiLocators
)

class WiFiPage(NetworkHomePage):

    # =====================================================
    # OPEN WIFI
    # =====================================================

    def open_wifi_page(self):

        self.open_network_tab()

        self.sleep(3)

        self.click(
            WiFiLocators
            .WIFI_TILE
        )

        self.sleep(3)

        print("Opened WiFi page")

    # =====================================================
    # EDIT WIFI NAME
    # =====================================================

    def edit_wifi_name(
            self,
            wifi_name
    ):

        self.click(
            WiFiLocators
            .EDIT_WIFI_NAME_BUTTON
        )

        self.sleep(2)

        input_field = self.wait_for_element(
            WiFiLocators
            .WIFI_NAME_INPUT
        )

        input_field.clear()

        self.sleep(1)

        input_field.send_keys(
            wifi_name
        )

        print(
            f"Entered WiFi name: "
            f"{wifi_name}"
        )

        self.sleep(2)

        self.click(
            WiFiLocators
            .SAVE_WIFINAME_BUTTON
        )

        print("WiFi name saved")


        self.sleep(7)

        self.click(
            WiFiLocators
            .OK_BUTTON
        )

    # =====================================================
    # CHANGE PASSWORD
    # =====================================================

    def change_wifi_password(
            self,
            password
    ):

        self.click(
            WiFiLocators
            .CHANGE_PASSWORD_BUTTON
        )

        self.sleep(3)

        password_input = (
            self.wait_for_element(
                WiFiLocators
                .PASSWORD_INPUT
            )
        )

        password_input.clear()

        password_input.send_keys(
            password
        )

        print("Entered password")

        self.sleep(2)

        confirm_input = (
            self.wait_for_element(
                WiFiLocators
                .CONFIRM_PASSWORD_INPUT
            )
        )

        confirm_input.clear()

        confirm_input.send_keys(
            password
        )

        print("Entered confirm password")

        self.sleep(2)

        self.click(
            WiFiLocators
            .SAVE_CHANGEPASSWORD_BUTTON
        )

        print("Password changed")

        self.sleep(5)

        self.click(
            WiFiLocators
            .OK_BUTTON
        )

    # =====================================================
    # RETURN HOME PAGE
    # =====================================================

    def return_to_home_page(self):

        self.click(
            WiFiLocators
            .HOME_TAB
        )

        self.sleep(3)

        print(
            "Returned to Home Page"
        )

    # =====================================================
    # COMPLETE WIFI FLOW
    # =====================================================

    def perform_wifi_flow(
            self,
            wifi_name,
            password
    ):

        # ============================================
        # STEP 1 → OPEN WIFI
        # ============================================

        self.open_wifi_page()

        # ============================================
        # STEP 2 → EDIT WIFI NAME
        # ============================================

        self.edit_wifi_name(
            wifi_name
        )

        # ============================================
        # STEP 3 → OPEN WIFI AGAIN
        # ============================================

        self.open_wifi_page()

        # ============================================
        # STEP 4 → CHANGE PASSWORD
        # ============================================

        self.change_wifi_password(
            password
        )

        # ============================================
        # STEP 5 → RETURN HOME
        # ============================================

        self.return_to_home_page()

        print(
            "WiFi flow completed"
        )