from core.base_page import BasePage
from locators.more.more_locator import MoreLocators


class MoreHomePage(BasePage):

    def open_more_tab(self):

        self.click(
            MoreLocators.MORE_TAB
        )

        self.sleep(3)

        print("Opened More tab")

    def return_home_page(self):

        self.click(
            MoreLocators.HOME_TAB
        )

        self.sleep(3)

        print(
            "Returned to Home page"
        )