from pages.more.more_home_page import (
    MoreHomePage
)

from locators.more.buy_extender.buy_extender_locators import BuyExtenderLocators


class BuyExtenderPage(MoreHomePage):

    def open_buy_extender(self):

        self.open_more_tab()

        self.click(
            BuyExtenderLocators
            .BUY_EXTENDER_OPTION
        )

        self.sleep(5)

        self.logger.info(
            "Opened Buy Extender"
        )

        self.driver.back()

        self.sleep(2)

        self.return_home_page()