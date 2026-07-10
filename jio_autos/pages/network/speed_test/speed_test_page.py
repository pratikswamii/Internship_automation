from appium.webdriver.common.appiumby import AppiumBy
from pages.network.network_home_page import (
    NetworkHomePage
)

from locators.network.Speed_test.speed_test_locators import (
    SpeedTestLocators
)



class SpeedTestPage(NetworkHomePage):

    # =====================================================
    # OPEN SPEED TEST PAGE
    # =====================================================

    def open_speed_test_page(self):

        self.open_network_tab()

        self.sleep(3)

        self.click(
            SpeedTestLocators
            .SPEED_TEST_TILE
        )

        self.sleep(3)

        self.logger.info(
            "Opened Speed Test page"
        )

    # =====================================================
    # CHOOSE DEVICE
    # =====================================================

    def get_device_locator(
            self,
            device_name
    ):
        return (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().text("{device_name}")'
        )

    def choose_device(
            self,
            device_name
    ):

        self.click(
            SpeedTestLocators
            .DEVICE_DROPDOWN
        )

        self.sleep(3)

        if device_name == "Jio Router":

            device_locator = (
                AppiumBy.ACCESSIBILITY_ID,
                "speedtest dropdown radio button_0"

            )

        else:

            device_locator = (
                AppiumBy.ACCESSIBILITY_ID,
                "speedtest dropdown radio button device"
            )

        element = self.wait_for_element(
            device_locator
        )

        element.click()

        self.sleep(5)

        self.logger.info(
            f"Selected Device: "
            f"{device_name}"
        )
    # =====================================================
    # START ROUTER SPEED TEST
    # =====================================================

    def start_router_speed_test(self):

        button = self.wait_for_element(
            SpeedTestLocators
            .TEST_ROUTER_SPEED_BUTTON
        )

        button.click()

        self.logger.info(
            "Started router speed test"
        )

        # ============================================
        # WAIT 1 MIN 30 SEC
        # ============================================

        self.sleep(90)

    # =====================================================
    # CHECK SPEED RESULTS
    # =====================================================

    def check_speed_results(self):

        self.logger.info(
            "Waiting for speed test "
            "to complete..."
        )

        self.sleep(90)

        speed_elements = self.driver.find_elements(
            AppiumBy.XPATH,
            '//android.widget.TextView'
        )

        speeds = []

        for element in speed_elements:

            text = element.text.strip()

            try:
                float(text)
                speeds.append(text)
            except:
                continue

        if len(speeds) >= 2:

            download_speed = speeds[0]
            upload_speed = speeds[1]

            self.logger.info(
                f"Download Speed: "
                f"{download_speed} Mbps"
            )

            self.logger.info(
                f"Upload Speed: "
                f"{upload_speed} Mbps"
            )

        else:

            self.logger.info(
                "Speed values not found"
            )

    # =====================================================
    # RETURN NETWORK PAGE
    # =====================================================

    def return_to_network_page(self):

        self.driver.back()

        self.sleep(3)

        self.logger.info(
            "Returned to Network page"
        )

    # =====================================================
    # RETURN HOME PAGE
    # =====================================================

    def return_to_home_page(self):

        self.click(
            SpeedTestLocators
            .HOME_TAB
        )

        self.sleep(3)

        self.logger.info(
            "Returned to Home page"
        )

    # =====================================================
    # COMPLETE SPEED TEST FLOW
    # =====================================================

    def perform_speed_test_flow(self,device_name):

        self.open_speed_test_page()

        self.choose_device(device_name)

        self.start_router_speed_test()

        self.check_speed_results()

        self.return_to_network_page()

        self.return_to_home_page()

        self.logger.info(
            "Speed Test flow completed"
        )