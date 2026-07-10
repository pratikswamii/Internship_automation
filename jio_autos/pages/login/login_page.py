import time

from core.base_page import (
    BasePage
)

from locators.login.login_locators import (
    LoginLocators
)
from utils.logger import (
    step,
    success,
    warning_step,
    failure
)

class AppState:

    HOME = "HOME"

    LOGIN = "LOGIN"

    UNKNOWN = "UNKNOWN"


class LoginPage(BasePage):

    # =====================================================
    # LOGIN FLOW
    # =====================================================
    def is_logged_in(self):

        return self.is_visible(
            LoginLocators.HOME_TAB,
            timeout=3
        )

    def is_login_screen(self):

        return self.is_visible(
            LoginLocators.GET_OTP_BUTTON,
            timeout=3
        )

    def get_application_state(self):

        self.logger.info(
            "Detecting application state..."
        )

        if self.is_logged_in():
            self.logger.info(
                "Application State: HOME"
            )

            return AppState.HOME

        if self.is_login_screen():
            self.logger.info(
                "Application State: LOGIN"
            )

            return AppState.LOGIN

        self.logger.warning(
            "Application State: UNKNOWN"
        )

        return AppState.UNKNOWN

    def perform_login_flow(
            self,
            mobile_number
    ):
        step(self.logger,"Launch jioHome Application")

        step(
            self.logger,
            "Enter Mobile Number"
        )
        # self.logger.info(
        #     f"Entering mobile number: "
        #     f"{mobile_number}"
        # )

        success(
            self.logger,
            f"Mobile number entered: {mobile_number}"
        )
        # self.enter_text(
        #     LoginLocators
        #     .MOBILE_INPUT,
        #     mobile_number
        # )
        success(
            self.logger,
            "Get OTP button clicked"
        )
        # self.logger.info(
        #     "Waiting for Get OTP "
        #     "button to enable"
        # )

        self.wait_until_enabled(
            LoginLocators
            .GET_OTP_BUTTON
        )

        self.click(
            LoginLocators
            .GET_OTP_BUTTON
        )

        self.logger.info(
            "Clicked Get OTP"
        )

        self.wait_for_manual_otp()

    def login(
            self,
            mobile_number
    ):

        state = (
            self.get_application_state()
        )

        # ==========================================
        # ALREADY LOGGED IN
        # ==========================================

        if state == AppState.HOME:
            success(
                self.logger,
                "Already logged in. "
                "Skipping login flow."
            )

            return True

        # ==========================================
        # LOGIN REQUIRED
        # ==========================================

        if state == AppState.LOGIN:
            return self.perform_login_flow(
                mobile_number
            )

        # ==========================================
        # UNKNOWN STATE
        # ==========================================

        failure(
            self.logger,
            "Unable to determine application state"
        )

        raise AssertionError(
            "Unknown application state"
        )

    # =====================================================
    # WAIT FOR MANUAL OTP
    # =====================================================

    def wait_for_manual_otp(self):
        step(
            self.logger,
            "Wait For OTP Entry"
        )
        # self.logger.info(
        #     "Waiting for manual OTP entry"
        # )

        while True:

            # ==========================================
            # SUBMIT BUTTON ENABLED
            # ==========================================

            if self.is_enabled(
                    LoginLocators
                    .SUBMIT_BUTTON
            ):

                self.logger.info(
                    "Submit button enabled"
                )

                self.click(
                    LoginLocators
                    .SUBMIT_BUTTON
                )

                self.logger.info(
                    "Clicked Submit button"
                )

                # ==========================================
                # WAIT FOR RESPONSE
                # ==========================================

                time.sleep(3)

                # ==========================================
                # INVALID OTP FLOW
                # ==========================================

                if self.is_visible(
                        LoginLocators
                        .OOPS_POPUP,
                        timeout=5
                ):

                    warning_step(
                        self.logger,
                        "Invalid OTP entered"
                    )

                    if self.is_visible(
                            LoginLocators
                            .OK_BUTTON,
                            timeout=5
                    ):

                        self.click(
                            LoginLocators
                            .OK_BUTTON
                        )

                        self.logger.info(
                            "Clicked OK on "
                            "Oops popup"
                        )
                        warning_step(
                            self.logger,
                            "Waiting for OTP re-entry"
                        )
                        # self.logger.info(
                        #     "Please re-enter OTP"
                        # )

                        continue

                # ==========================================
                # LOGIN SUCCESS
                # ==========================================
                success(
                    self.logger,
                    "Login successful"
                )

                return True

            # ==========================================
            # WAIT FOR OTP
            # ==========================================

            self.logger.info(
                "Waiting for OTP..."
            )

            time.sleep(2)

            # ==========================================
            # RESEND OTP FLOW
            # ==========================================

            if self.is_visible(
                    LoginLocators
                    .RESEND_OTP_BUTTON,
                    timeout=2
            ):

                self.logger.info(
                    "Clicking Resend OTP"
                )

                self.click(
                    LoginLocators
                    .RESEND_OTP_BUTTON
                )

    # =====================================================
    # HANDLE TUTORIAL
    # =====================================================

    def handle_tutorial_if_present(self):

        step(
            self.logger,
            "Handle Tutorial Screens"
        )
        # ==========================================
        # HANDLE NEXT BUTTONS
        # ==========================================

        for _ in range(5):

            if self.is_visible(
                    LoginLocators
                    .NEXT_BUTTON,
                    timeout=3
            ):

                self.click(
                    LoginLocators
                    .NEXT_BUTTON
                )

                success(
                    self.logger,
                    "Tutorial Next clicked"
                )

                time.sleep(2)

            else:

                break

        # ==========================================
        # HANDLE DONE BUTTON
        # ==========================================

        if self.is_visible(
                LoginLocators
                .DONE_BUTTON,
                timeout=3
        ):

            self.click(
                LoginLocators
                .DONE_BUTTON
            )

            success(
                self.logger,
                "Tutorial completed"
            )

            time.sleep(2)

        # ==========================================
        # HANDLE GET STARTED BUTTON
        # ==========================================

        elif self.is_visible(
                LoginLocators
                .GET_STARTED_BUTTON,
                timeout=3
        ):

            self.click(
                LoginLocators
                .GET_STARTED_BUTTON
            )

            success(
                self.logger,
                "Get Started clicked"
            )

            time.sleep(2)

        else:

            self.logger.info(
                "Tutorial not displayed"
            )