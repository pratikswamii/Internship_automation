from locators.more.About_App.about_app_locators import AboutAppLocators
from pages.more.more_home_page import (
    MoreHomePage
)





class AboutAppPage(MoreHomePage):

    # =====================================================
    # OPEN ABOUT APP
    # =====================================================

    def open_about_app(self):

        self.open_more_tab()

        self.click(
            AboutAppLocators
            .ABOUT_APP_OPTION
        )

        self.sleep(3)

        self.logger.info(
            "Opened About App"
        )

    # =====================================================
    # FETCH APP VERSION
    # =====================================================

    def fetch_app_version(self):

        self.click(
            AboutAppLocators
            .APP_VERSION_OPTION
        )

        self.sleep(3)

        elements = self.find_elements(
            AboutAppLocators
            .APP_VERSION_TEXT
        )

        for element in elements:

            text = element.text.strip()

            if "." in text:

                self.logger.info(
                    f"App Version: "
                    f"{text}"
                )

                break

        self.driver.back()

        self.sleep(2)

        self.logger.info(
            "Returned from App Version"
        )

    # =====================================================
    # OPEN LEGAL
    # =====================================================

    def open_legal(self):

        self.click(
            AboutAppLocators
            .LEGAL_OPTION
        )

        self.sleep(5)

        self.logger.info(
            "Opened Legal page"
        )

        self.driver.back()

        self.sleep(2)

        self.logger.info(
            "Returned from Legal page"
        )

        self.click(
            AboutAppLocators
            .ABOUT_APP_OPTION
        )



    # =====================================================
    # COMPLETE ABOUT APP FLOW
    # =====================================================

    def perform_about_app_flow(self):

        self.open_about_app()

        self.fetch_app_version()

        self.open_legal()

        self.return_home_page()

        self.logger.info(
            "About App flow completed"
        )