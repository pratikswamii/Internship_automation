from locators.more.IoT_onboarding.IoT_onboarding_locators import IoTOnboardingLocators
from pages.more.more_home_page import (
    MoreHomePage
)




class IoTOnboardingPage(MoreHomePage):

    def open_iot_onboarding(self):

        self.open_more_tab()

        self.click(
            IoTOnboardingLocators
            .IOT_OPTION
        )

        self.sleep(5)

        self.logger.info(
            "Opened IoT Onboarding"
        )

        self.driver.back()

        self.sleep(2)

        self.return_home_page()