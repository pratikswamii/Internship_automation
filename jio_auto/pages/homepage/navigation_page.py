import time

from appium.webdriver.common.appiumby import AppiumBy

from core.base_page import BasePage
from locators.homepage.navigation_locators import NavigationLocators


class NavigationPage(BasePage):

    def verify_homepage_loaded(self):

        assert self.is_visible(
            NavigationLocators.HOME_PAGE,
            timeout=20
        ), "Homepage not loaded"

    def open_module_and_return(self, module_name):

        locator = NavigationLocators.MODULES[module_name]

        self.click(locator)

        time.sleep(3)

        self.return_to_homepage()

        time.sleep(2)

    def return_to_homepage(self):
        self.click(
            NavigationLocators.HOME_TAB
        )

        assert self.is_visible(
            NavigationLocators.HOME_PAGE,
            timeout=10
        ), "Failed to return homepage"