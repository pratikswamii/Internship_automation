from locators.more.Logout.logout_locators import LogoutLocators
from pages.more.more_home_page import (
    MoreHomePage
)




class LogoutPage(MoreHomePage):

    def logout(self):

        self.open_more_tab()

        self.click(
            LogoutLocators
            .LOGOUT_OPTION
        )
        self.click(
            LogoutLocators
            .LOGOUT_TAB
        )

        self.sleep(5)

        self.logger.info(
            "Logout clicked"
            "Logout successful"
        )
