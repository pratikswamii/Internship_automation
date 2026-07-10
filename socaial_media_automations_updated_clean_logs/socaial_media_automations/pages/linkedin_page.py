import time

from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage
from utils.validators import Validators
from utils.loggers import (
    log_info, log_warning, log_error,
    log_page_load_start, log_page_load_success,
    log_navigation, log_network_error,
    log_blocking_result, log_failure_reason
)


class LinkedinPage(BasePage):

    APP_PACKAGE = "com.linkedin.android"

    SEARCH_TEXT = "jio"

    def open_search(self):

        log_info("Opening LinkedIn search...")
        print("Opening LinkedIn search...")

        opened = self.click_element([
            '//*[contains(@content-desc,"Search")]',
            '//*[contains(@text,"Search")]',
            '//*[contains(@resource-id,"search")]'
        ])

        if opened:
            log_navigation("LinkedIn search")
        else:
            log_failure_reason("LinkedIn search bar not found")

        time.sleep(4)

        return opened

    def perform_search(self):

        log_info(f"Performing LinkedIn search: {self.SEARCH_TEXT}")
        print(f"Searching for: {self.SEARCH_TEXT}")

        # Click actual search textbox first
        clicked = self.click_element([
            '//android.widget.EditText',
            '//*[contains(@text,"Search")]',
            '//*[contains(@resource-id,"search_bar")]'
        ])

        time.sleep(2)

        if not clicked:
            log_failure_reason("LinkedIn search textbox not found")
            print("Search textbox not found")
            return False

        try:

            elements = self.driver.find_elements(
                AppiumBy.CLASS_NAME,
                "android.widget.EditText"
            )

            if not elements:
                log_failure_reason("No editable LinkedIn textbox found")
                print("No editable textbox found")
                return False

            search_box = elements[0]

            search_box.clear()
            search_box.click()

            time.sleep(1)

            search_box.send_keys(self.SEARCH_TEXT)

            time.sleep(3)

        except Exception as e:
            log_error(f"LinkedIn typing failed: {e}")
            print(f"Typing failed: {e}")
            return False

        # Press enter/search from keyboard
        try:
            self.driver.press_keycode(66)
        except:
            pass

        time.sleep(8)

        log_info(f"LinkedIn search submitted: {self.SEARCH_TEXT}")
        return True

    def validate_results(self):

        log_info("Validating LinkedIn search results...")
        print("Validating LinkedIn results...")

        source = self.get_page_source().lower()

        if Validators.detect_network_error(source):
            log_network_error()
            print("Network error detected")
            return True

        keywords = [
            "jio",
            "people",
            "posts",
            "companies",
            "jobs"
        ]

        for keyword in keywords:

            if keyword.lower() in source:
                log_info(f"LinkedIn loaded keyword found: {keyword}")
                print(f"Loaded keyword found: {keyword}")
                return False

        log_failure_reason("No LinkedIn search results loaded")
        print("No search results loaded")
        return True

    def validate_blocking(self):

        log_info("LinkedIn blocking validation started")
        log_page_load_start("LinkedIn homepage")

        self.launch_app()

        time.sleep(10)

        opened = self.open_search()

        if not opened:
            log_failure_reason("Could not open LinkedIn search")
            print("Could not open search")
            log_blocking_result(True)
            return True

        searched = self.perform_search()

        if not searched:
            log_failure_reason("LinkedIn search operation failed")
            print("Search operation failed")
            log_blocking_result(True)
            return True

        blocked = self.validate_results()

        if not blocked:
            log_page_load_success("LinkedIn search results")

        log_info(f"\nLINKEDIN BLOCKED: {blocked}")
        print(f"\nLINKEDIN BLOCKED: {blocked}")

        log_blocking_result(blocked)
        return blocked
