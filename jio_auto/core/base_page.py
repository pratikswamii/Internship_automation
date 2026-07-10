import time
import logging

from appium.webdriver.common.appiumby import AppiumBy

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from selenium.common.exceptions import (
    TimeoutException,
    StaleElementReferenceException
)



logger = logging.getLogger(__name__)


class BasePage:

    def __init__(self, driver):

        self.driver = driver

        self.logger = logger

    # =========================================================
    # WAIT METHODS
    # =========================================================

    def wait_for_element(self, locator, timeout=20):

        return WebDriverWait(
            self.driver,
            timeout
        ).until(
            EC.visibility_of_element_located(locator)
        )

    def wait_for_clickable(self, locator, timeout=20):

        return WebDriverWait(
            self.driver,
            timeout
        ).until(
            EC.element_to_be_clickable(locator)
        )

    def wait_until_enabled(self, locator, timeout=30):

        end_time = time.time() + timeout

        while time.time() < end_time:

            try:

                element = self.wait_for_element(locator)

                if element.is_enabled():
                    return True

            except Exception:
                pass

            time.sleep(1)

        raise Exception(
            f"Element not enabled: {locator}"
        )

    # =========================================================
    # CLICK METHODS
    # =========================================================

    def click(self, locator, timeout=20):

        element = self.wait_for_clickable(
            locator,
            timeout
        )

        element.click()

    def wait_and_click(self, locator, timeout=20):

        self.click(locator, timeout)

    def retry_click(self, locator, retries=3):

        for attempt in range(retries):

            try:

                self.click(locator)

                return

            except Exception:

                print(
                    f"Retry click failed: "
                    f"{attempt + 1}"
                )

                time.sleep(2)

        raise Exception(
            f"Unable to click locator: {locator}"
        )

    def click_if_visible(self, locator, timeout=5):

        if self.is_visible(locator, timeout):

            self.click(locator)

            return True

        return False

    def click_right_side_of_element(
            self,
            locator,
            x_offset=0.85
    ):

        element = self.wait_for_element(locator)

        location = element.location

        size = element.size

        start_x = location["x"]

        start_y = location["y"]

        width = size["width"]

        height = size["height"]

        click_x = start_x + int(width * x_offset)

        click_y = start_y + int(height / 2)

        self.driver.tap([(click_x, click_y)])

    # =========================================================
    # TEXT METHODS
    # =========================================================

    def clear(self, locator):

        element = self.wait_for_element(locator)

        element.clear()

    def enter_text(self, locator, text):

        element = self.wait_for_element(locator)

        # Focus field
        element.click()

        time.sleep(1)

        try:
            element.clear()
        except Exception:
            pass

        try:
            element.send_keys(text)

        except Exception:

            # Fallback for Compose text fields
            self.driver.execute_script(
                "mobile: type",
                {
                    "text": text
                }
            )

    def safe_send_keys(self, locator, text):

        self.enter_text(locator, text)

    def get_text(self, locator):

        element = self.wait_for_element(locator)

        return element.text

    # =========================================================
    # VISIBILITY METHODS
    # =========================================================

    def is_visible(self, locator, timeout=5):

        try:

            WebDriverWait(
                self.driver,
                timeout
            ).until(
                EC.visibility_of_element_located(locator)
            )

            return True

        except TimeoutException:

            return False

    def is_enabled(self, locator):

        try:

            return self.wait_for_element(
                locator
            ).is_enabled()

        except Exception:

            return False

    # =========================================================
    # NAVIGATION METHODS
    # =========================================================

    def navigate_back(self):

        self.driver.back()

    # =========================================================
    # SCROLL METHODS
    # =========================================================

    def scroll_to_text(self, text):

        locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiScrollable('
            'new UiSelector().scrollable(true)'
            ').scrollIntoView('
            f'new UiSelector().textContains("{text}")'
            ')'
        )

        return self.wait_for_element(locator)

    def scroll_down(self):

        size = self.driver.get_window_size()

        start_x = size["width"] // 2

        start_y = int(size["height"] * 0.8)

        end_y = int(size["height"] * 0.3)

        self.driver.swipe(
            start_x,
            start_y,
            start_x,
            end_y,
            1000
        )

    # =========================================================
    # UTILITY METHODS
    # =========================================================

    def sleep(self, seconds):

        time.sleep(seconds)

    def press_android_key(self, keycode):

        self.driver.press_keycode(keycode)

    def safe_toggle(
            self,
            locator,
            desired_state=True
    ):

        element = self.wait_for_element(locator)

        current_state = (
            str(
                element.get_attribute("checked")
            ).lower() == "true"
        )

        if current_state != desired_state:

            element.click()

    def get_element_attribute(
            self,
            locator,
            attribute
    ):

        element = self.wait_for_element(locator)

        return element.get_attribute(attribute)

    def get_text_locator(self, text):

        return (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().text("{text}")'
        )

    def find_elements(self, locator):

        return self.driver.find_elements(*locator)

