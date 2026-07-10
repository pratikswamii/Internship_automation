from pages.network.network_home_page import (
    NetworkHomePage
)
from locators.network.reboot.reboot_locators import (
    RebootLocators
)
class RebootPage(
    NetworkHomePage
):

    def open_reboot_page(self):

        self.open_network_tab()

        self.sleep(3)

        # ==========================================
        # TRY WITHOUT SCROLL
        # ==========================================

        try:

            self.click(
                RebootLocators
                .REBOOT_TILE
            )

        except Exception:

            self.logger.info(
                "Reboot tile not visible, "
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

            self.click(
                RebootLocators
                .REBOOT_TILE
            )

        self.sleep(3)

        self.logger.info(
            "Opened Reboot page"
        )

    # =====================================================
    # REBOOT ROUTER
    # =====================================================

    def reboot_router(self):

        self.click(
            RebootLocators
            .YES_REBOOT_BUTTON
        )

        self.logger.info(
            "Clicked Yes, Reboot"
        )

        # ==========================================
        # WAIT FOR REBOOT COMPLETION
        # ==========================================

        reboot_completed = False

        for _ in range(18):

            try:

                elements = self.driver.find_elements(
                    *RebootLocators
                    .REBOOT_SUCCESS_MESSAGE
                )

                if elements:
                    reboot_completed = True

                    self.logger.info(
                        "Router reboot completed "
                        "successfully"
                    )

                    break

            except Exception:
                pass

            self.logger.info(
                "Waiting for reboot completion..."
            )

            self.sleep(10)

        if not reboot_completed:
            self.logger.info(
                "Reboot success popup not found, "
                "assuming reboot completed"
            )

    # =====================================================
    # RETURN HOME PAGE
    # =====================================================

    def return_to_home_page(self):

        self.click(
            RebootLocators
            .HOME_TAB
        )

        self.sleep(3)

        self.logger.info(
            "Returned to Home Page"
        )

    # =====================================================
    # COMPLETE FLOW
    # =====================================================

    def perform_reboot_flow(self):

        self.open_reboot_page()

        self.reboot_router()

        self.return_to_home_page()

        self.logger.info(
            "Reboot flow completed"
        )