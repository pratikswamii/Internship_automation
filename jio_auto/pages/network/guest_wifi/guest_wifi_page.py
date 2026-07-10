from pages.network.network_home_page import (
    NetworkHomePage
)

from locators.network.guest_wifi.guest_wifi_locators import (
    GuestWiFiLocators
)



class GuestWiFiPage(
    NetworkHomePage
):


    def open_guest_wifi_page(self):

        self.open_network_tab()

        self.sleep(3)

        self.click(
            GuestWiFiLocators
            .GUEST_WIFI_CARD
        )

        print(
            "Opened Guest WiFi page"
        )

    def edit_guest_wifi_name(
            self,
            wifi_name
    ):

        self.click(
            GuestWiFiLocators
            .EDIT_WIFI_NAME_BUTTON
        )

        self.sleep(3)

        wifi_name_field = (
            self.wait_for_element(
                GuestWiFiLocators
                .GUEST_WIFI_NAME_INPUT
            )
        )

        wifi_name_field.clear()

        wifi_name_field.send_keys(
            wifi_name
        )

        print(
            f"Entered Guest WiFi "
            f"name: {wifi_name}"
        )

        self.sleep(2)

        self.click(
            GuestWiFiLocators
            .SAVE_WIFI_NAME_BUTTON
        )

        print(
            "Guest WiFi name saved"
        )

        self.sleep(5)

        self.click(
            GuestWiFiLocators
            .Click_ok
        )

    def change_guest_wifi_password(
            self,
            password
    ):





        self.click(
            GuestWiFiLocators
            .CHANGE_PASSWORD_BUTTON
        )

        self.sleep(3)

        password_field = (
            self.wait_for_element(
                GuestWiFiLocators
                .PASSWORD_INPUT
            )
        )

        password_field.clear()

        password_field.send_keys(
            password
        )

        print(
            "Entered password"
        )

        confirm_password_field = (
            self.wait_for_element(
                GuestWiFiLocators
                .CONFIRM_PASSWORD_INPUT
            )
        )

        confirm_password_field.clear()

        confirm_password_field.send_keys(
            password
        )

        print(
            "Confirmed password"
        )

        self.sleep(2)

        self.click(
            GuestWiFiLocators
            .SAVE_PASSWORD_BUTTON
        )

        print(
            "Guest WiFi password saved"
        )

        self.sleep(5)

        self.click(
            GuestWiFiLocators
            .Click_ok
        )

    # =====================================================
    # RETURN HOME PAGE
     # =====================================================

    def return_to_home_page(self):
        self.click(
            GuestWiFiLocators
            .HOME_TAB
        )

        self.sleep(3)

        print(
            "Returned to Home Page"
        )

    def perform_guest_wifi_flow(
            self,
            wifi_name,
            password
    ):
        self.open_guest_wifi_page()

        self.edit_guest_wifi_name(
            wifi_name
        )
        self.sleep(3)
        self.open_guest_wifi_page()

        self.change_guest_wifi_password(
            password
        )

        self.return_to_home_page()

        print(
            "Guest WiFi flow completed"
        )





