from pages.network.network_home_page import (
    NetworkHomePage
)

from locators.network.guest_wifi.guest_wifi_locators import (
    GuestWiFiLocators
)

from selenium.webdriver.support.ui import (
    WebDriverWait
)

from selenium.webdriver.support import (
    expected_conditions as EC
)



class GuestWiFiPage(
    NetworkHomePage
):

    def open_guest_wifi_page(self):

        self.open_network_tab()

        self.wait_for_element(
            GuestWiFiLocators.GUEST_WIFI_CARD
        )

        self.click(
            GuestWiFiLocators.GUEST_WIFI_CARD
        )

        self.logger.info(
            "Opened Guest WiFi page"
        )

    def edit_guest_wifi_name(
            self,
            wifi_name: str
    ):

        self.click(
            GuestWiFiLocators.EDIT_WIFI_NAME_BUTTON
        )

        wifi_name_field = self.wait_for_element(
            GuestWiFiLocators.GUEST_WIFI_NAME_INPUT
        )

        wifi_name_field.clear()

        wifi_name_field.send_keys(
            wifi_name
        )

        self.click(
            GuestWiFiLocators.SAVE_WIFI_NAME_BUTTON
        )

        self.logger.info(
            f"Guest WiFi name updated: {wifi_name}"
        )

        self.wait_for_element(
            GuestWiFiLocators.SUCCESS_MESSAGE,
            timeout=20
        )

        WebDriverWait(
            self.driver,
            20
        ).until_not(
            EC.presence_of_element_located(
                GuestWiFiLocators.SUCCESS_MESSAGE
            )
        )


    def wait_for_wifi_name_update_completion(self):

        self.wait_for_element(
            GuestWiFiLocators.SUCCESS_MESSAGE,
            timeout=20
        )

        self.logger.info(
            "WiFi name updated successfully"
        )

        self.wait_for_clickable(
            GuestWiFiLocators.CHANGE_PASSWORD_BUTTON,
            timeout=20
        )

    def wait_for_change_password_sheet(self):

        password_field = self.wait_for_element(
            GuestWiFiLocators.PASSWORD_INPUT,
            timeout=30
        )

        self.logger.info(
            "Change Password bottom sheet opened"
        )

        return password_field

    def change_guest_wifi_password(
            self,
            password: str
    ):

        self.logger.info(
            "Opening Change Password sheet"
        )

        self.click(
            GuestWiFiLocators.CHANGE_PASSWORD_BUTTON
        )

        password_field = (
            self.wait_for_change_password_sheet()
        )

        password_field.clear()

        password_field.send_keys(
            password
        )

        self.logger.info(
            "Password entered"
        )

        confirm_password_field = (
            self.wait_for_element(
                GuestWiFiLocators.CONFIRM_PASSWORD_INPUT,
                timeout=30
            )
        )

        confirm_password_field.clear()

        confirm_password_field.send_keys(
            password
        )

        self.logger.info(
            "Confirm password entered"
        )

        self.click(
            GuestWiFiLocators.SAVE_PASSWORD_BUTTON
        )

        self.wait_for_element(
            GuestWiFiLocators.SUCCESS_MESSAGE,
            timeout=20
        )

        WebDriverWait(
            self.driver,
            20
        ).until_not(
            EC.presence_of_element_located(
                GuestWiFiLocators.SUCCESS_MESSAGE
            )
        )

        self.logger.info(
            "Guest WiFi password updated successfully"
        )



    # =====================================================
    # RETURN HOME PAGE
    # =====================================================

    def return_to_home_page(self):
        WebDriverWait(
            self.driver,
            20
        ).until_not(
            EC.presence_of_element_located(
                GuestWiFiLocators.SUCCESS_MESSAGE
            )
        )

        self.driver.back()

        self.driver.back()

        self.logger.info(
            "Returned to Home Page"
        )

    def perform_guest_wifi_flow(
            self,
            wifi_name: str,
            password: str
    ):

        self.logger.info(
            "Starting Guest WiFi flow"
        )

        self.open_guest_wifi_page()

        self.edit_guest_wifi_name(
            wifi_name
        )

        self.change_guest_wifi_password(
            password
        )

        self.return_to_home_page()

        self.logger.info(
            "Guest WiFi flow completed successfully"
        )