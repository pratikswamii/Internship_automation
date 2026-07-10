from appium.webdriver.common.appiumby import (
    AppiumBy
)

from pages.network.network_home_page import (
    NetworkHomePage
)

from locators.network.dignostics.diagnostics_locators import (
    RunDiagnosticsLocators
)


class RunDiagnosticsPage(
    NetworkHomePage
):

    # =====================================================
    # OPEN RUN DIAGNOSTICS PAGE
    # =====================================================

    def open_run_diagnostics_page(self):

        self.open_network_tab()

        self.sleep(3)

        diagnostics_opened = False

        for _ in range(3):

            try:

                elements = self.driver.find_elements(
                    *RunDiagnosticsLocators
                    .RUN_DIAGNOSTICS_TILE
                )

                if elements:
                    elements[0].click()

                    diagnostics_opened = True

                    self.logger.info(
                        "Opened Run Diagnostics page"
                    )

                    break

            except Exception:
                pass

            self.logger.info(
                "Run Diagnostics not visible, "
                "scrolling..."
            )

            self.driver.execute_script(
                "mobile: swipeGesture",
                {
                    "left": 300,
                    "top": 1200,
                    "width": 400,
                    "height": 600,
                    "direction": "up",
                    "percent": 0.5
                }
            )

            self.sleep(2)

        if not diagnostics_opened:
            raise Exception(
                "Run Diagnostics tile not found"
            )

        self.sleep(5)

    # =====================================================
    # SELECT DIAGNOSTICS OPTION
    # =====================================================

    def select_diagnostics_option(
            self,
            diagnostics_option
    ):

        option_locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().text("{diagnostics_option}")'
        )

        self.click(
            option_locator
        )

        self.logger.info(
            f"Selected diagnostics option: "
            f"{diagnostics_option}"
        )

    # =====================================================
    # RUN DIAGNOSTICS
    # =====================================================

    def run_diagnostics(self):

        self.click(
            RunDiagnosticsLocators
            .RUN_DIAGNOSTICS_BUTTON
        )

        self.logger.info(
            "Clicked Run Diagnostics"
        )

        # ==========================================
        # WAIT FOR PROCESS
        # ==========================================

        self.sleep(20)

        self.logger.info(
            "Diagnostics completed"
        )

    # =====================================================
    # RETURN TO NETWORK PAGE
    # =====================================================

    def return_to_network_page(self):

        # ==========================================
        # BACK FROM RESULTS SCREEN
        # ==========================================

        self.driver.back()

        self.sleep(3)

        # ==========================================
        # BACK FROM DIAGNOSTICS PAGE
        # ==========================================

        self.driver.back()

        self.sleep(3)

        self.logger.info(
            "Returned to Network page"
        )

    # =====================================================
    # RETURN HOME PAGE
    # =====================================================

    def return_to_home_page(self):

        self.click(
            RunDiagnosticsLocators
            .HOME_TAB
        )

        self.sleep(3)

        self.logger.info(
            "Returned to Home page"
        )

    # =====================================================
    # COMPLETE FLOW
    # =====================================================

    def perform_run_diagnostics_flow(
            self,
            diagnostics_option
    ):

        self.open_run_diagnostics_page()

        self.select_diagnostics_option(
            diagnostics_option
        )

        self.run_diagnostics()

        self.return_to_network_page()

        self.return_to_home_page()

        self.logger.info(
            "Run Diagnostics flow completed"
        )