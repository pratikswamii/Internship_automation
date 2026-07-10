import time

from core.base_page import (
    BasePage
)

from locators.login.login_locators import (
    LoginLocators
)


class LoginPage(BasePage):

    # =====================================================
    # LOGIN FLOW
    # =====================================================

    def login(
            self,
            mobile_number
    ):

        print(
            "JioHome app opened"
        )

        print(
            f"Entering mobile number: "
            f"{mobile_number}"
        )

        self.enter_text(
            LoginLocators
            .MOBILE_INPUT,
            mobile_number
        )

        print(
            "Waiting for Get OTP "
            "button to enable"
        )

        self.wait_until_enabled(
            LoginLocators
            .GET_OTP_BUTTON
        )

        self.click(
            LoginLocators
            .GET_OTP_BUTTON
        )

        print(
            "Clicked Get OTP"
        )

        self.wait_for_manual_otp()

    # =====================================================
    # WAIT FOR MANUAL OTP
    # =====================================================

    def wait_for_manual_otp(self):

        print(
            "Waiting for manual OTP entry"
        )

        while True:

            # ==========================================
            # SUBMIT BUTTON ENABLED
            # ==========================================

            if self.is_enabled(
                    LoginLocators
                    .SUBMIT_BUTTON
            ):

                print(
                    "Submit button enabled"
                )

                self.click(
                    LoginLocators
                    .SUBMIT_BUTTON
                )

                print(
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

                    print(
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

                        print(
                            "Clicked OK on "
                            "Oops popup"
                        )

                        print(
                            "Please re-enter OTP"
                        )

                        continue

                # ==========================================
                # LOGIN SUCCESS
                # ==========================================

                print(
                    "Login Success"
                )

                # ==========================================
                # HANDLE TUTORIAL
                # ==========================================

                self.handle_tutorial_if_present()

                # ==========================================
                # VALIDATE HOME PAGE
                # ==========================================

                if self.is_visible(
                        LoginLocators
                        .HOME_TAB,
                        timeout=10
                ):

                    print(
                        "Home page loaded "
                        "successfully"
                    )

                return

            # ==========================================
            # WAIT FOR OTP
            # ==========================================

            print(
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

                print(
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

        print(
            "Checking tutorial screens"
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

                print(
                    "Clicked Next"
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

            print(
                "Clicked Done"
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

            print(
                "Clicked Get Started"
            )

            time.sleep(2)

        else:

            print(
                "Tutorial not displayed"
            )