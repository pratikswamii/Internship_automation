import time

from appium.webdriver.common.appiumby import AppiumBy

from utils.gestures import Gestures
from utils.config import *
from utils.loggers import (
    log_info, log_warning, log_error,
    log_app_launch, log_app_opened,
    log_click, log_click_success, log_click_failed,
    log_navigation, log_screenshot,
    log_blank_screen, log_network_error
)
from utils.validators import Validators


class BasePage:

    def __init__(self, driver, app_package):

        self.driver = driver
        self.app_package = app_package

    # =====================================================
    # APP CONTROLS
    # =====================================================

    def launch_app(self):

        log_app_launch(self.app_package)
        print(f"Launching {self.app_package}")

        self.driver.activate_app(self.app_package)

        time.sleep(WAIT_TIME)

        # Safe blank-screen check after launch
        try:
            if Validators.detect_blank_screen(self.driver):
                log_warning(f"Blank screen detected immediately after launching {self.app_package}")
            else:
                log_app_opened(self.app_package)
        except Exception:
            pass

    def close_app(self):

        log_info(f"Closing app: {self.app_package}")
        self.driver.terminate_app(self.app_package)

    # def clear_app_data(self):

    #     print("Clearing app data...")

    #     self.close_app()

    #     time.sleep(2)

    #     self.driver.execute_script(
    #         "mobile: shell",
    #         {
    #             "command": "pm",
    #             "args": ["clear", self.app_package]
    #         }
    #     )

        time.sleep(3)

    # =====================================================
    # COMMON HELPERS
    # =====================================================

    def find_element(self, selectors):

        for selector in selectors:

            try:
                elements = self.driver.find_elements(
                    AppiumBy.XPATH,
                    selector
                )

                if elements:
                    return elements[0]

            except:
                pass

        return None

    def click_element(self, selectors):

        element = self.find_element(selectors)

        if element:
            log_click_success(str(selectors[0]))
            element.click()
            return True

        log_click_failed(str(selectors[0]))
        return False

    def type_text(self, selectors, text):

        element = self.find_element(selectors)

        if not element:
            return False

        element.click()

        time.sleep(1)

        element.send_keys(text)

        return True

    def get_page_source(self):

        return self.driver.page_source.lower()

    def swipe_up(self):

        Gestures.swipe_up(self.driver)

    def take_screenshot(self, name):

        path = f"screenshots/{name}.png"
        self.driver.save_screenshot(path)
        log_screenshot(path)
