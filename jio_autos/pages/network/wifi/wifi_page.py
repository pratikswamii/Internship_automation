from pages.network.network_home_page import (
    NetworkHomePage
)

from selenium.webdriver.support.ui import (
    WebDriverWait
)

from selenium.webdriver.support import (
    expected_conditions as EC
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


        self.logger.info("Opened WiFi page")

    # =====================================================
    # EDIT WIFI NAME
    # =====================================================

    def edit_wifi_name(
            self,
            wifi_name
    ):
        self.click(
            WiFiLocators.EDIT_WIFI_NAME_BUTTON
        )

        wifi_name_field = self.wait_for_element(
            WiFiLocators.WIFI_NAME_INPUT
        )

        wifi_name_field.clear()

        wifi_name_field.send_keys(
            wifi_name
        )

        self.click(
            WiFiLocators.SAVE_WIFI_NAME_BUTTON
        )

        self.logger.info(
            f"WiFi name updated: {wifi_name}"
        )

        self.wait_for_element(
            WiFiLocators.SUCCESS_MESSAGE,
            timeout=20
        )

        WebDriverWait(
            self.driver,
            20
        ).until_not(
            EC.presence_of_element_located(
                WiFiLocators.SUCCESS_MESSAGE
            )
        )

    def wait_for_change_password_sheet(self):
        password_field = self.wait_for_element(
            WiFiLocators.PASSWORD_INPUT,
            timeout=30
        )

        self.logger.info(
            "Change Password bottom sheet opened"
        )

        return password_field

    # =====================================================
    # CHANGE PASSWORD
    # =====================================================

    def change_wifi_password(
            self,
            password
    ):
        self.logger.info(
            "Opening Change Password sheet"
        )

        self.click(
            WiFiLocators.CHANGE_PASSWORD_BUTTON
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
                WiFiLocators.CONFIRM_PASSWORD_INPUT,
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
            WiFiLocators.SAVE_PASSWORD_BUTTON
        )

        self.wait_for_element(
            WiFiLocators.SUCCESS_MESSAGE,
            timeout=20
        )

        WebDriverWait(
            self.driver,
            20
        ).until_not(
            EC.presence_of_element_located(
                WiFiLocators.SUCCESS_MESSAGE
            )
        )

        self.logger.info(
            "WiFi password updated successfully"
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
                WiFiLocators.SUCCESS_MESSAGE
            )
        )

        self.driver.back()

        self.driver.back()

        self.logger.info(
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
        # STEP 3 → CHANGE PASSWORD
        # ============================================

        self.change_wifi_password(
            password
        )

        # ============================================
        # STEP 4 → RETURN HOME
        # ============================================

        self.return_to_home_page()

        self.logger.info(
            "WiFi flow completed"
        )