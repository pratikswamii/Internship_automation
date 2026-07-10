from locators.more.help_support.help_support_locator import HelpSupportLocators
from pages.more.more_home_page import (
    MoreHomePage
)



class HelpSupportPage(MoreHomePage):

    def open_help_support(self):

        self.open_more_tab()

        self.click(
            HelpSupportLocators
            .HELP_SUPPORT_OPTION
        )

        self.sleep(5)

        self.logger.info(
            "Opened Help & Support"
        )

        self.driver.back()

        self.sleep(2)

        self.return_home_page()