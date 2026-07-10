from locators.more.FAQ.FAQ_locators import FAQsLocators
from pages.more.more_home_page import (
    MoreHomePage
)




class FAQsPage(MoreHomePage):

    def open_faqs(self):

        self.open_more_tab()

        self.click(
            FAQsLocators
            .FAQS_OPTION
        )

        self.sleep(5)

        self.logger.info(
            "Opened FAQs"
        )

        self.driver.back()

        self.sleep(2)

        self.return_home_page()