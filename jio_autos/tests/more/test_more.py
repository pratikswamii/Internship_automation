import allure

from pages.more.About_App.About_App_page import AboutAppPage
from pages.more.FAQ.FAQ_page import FAQsPage
from pages.more.Feedback.feedback_page import FeedbackPage
from pages.more.IoT_onboarding.IoT_onboarding_page import IoTOnboardingPage
from pages.more.Logout.logout_page import LogoutPage
from pages.more.buy_extender.buy_extender_page import (
    BuyExtenderPage
)
from pages.more.help_support.help_support_page import (
    HelpSupportPage
)

from utils.test_case import tc


@allure.feature("More")
class TestMore:


    # =====================================================
    # BUY EXTENDER
    # =====================================================


    def test_TC_0071_verify_navigation_to_buy_extender_section(
            self,
            driver
    ):

        page = BuyExtenderPage(driver)

        page.open_buy_extender()

    # =====================================================
    # IOT ONBOARDING
    # =====================================================


    def test_TC_0071_verify_navigation_to_iot_onboarding_section(
            self,
            driver
    ):

        page = IoTOnboardingPage(driver)

        page.open_iot_onboarding()

    # =====================================================
    # HELP SUPPORT
    # =====================================================


    def test_TC_0071_verify_navigation_to_help_support_section(
            self,
            driver
    ):

        page = HelpSupportPage(driver)

        page.open_help_support()

    # =====================================================
    # FAQ
    # =====================================================


    def test_TC_0071_verify_navigation_to_faqs_section(
            self,
            driver
    ):

        page = FAQsPage(driver)

        page.open_faqs()

    # =====================================================
    # FEEDBACK
    # =====================================================


    def test_TC_CUSTOM_004_verify_feedback_submission_functionality(
            self,
            driver
    ):

        page = FeedbackPage(driver)

        page.perform_feedback_flow(
            feedback_message=
            "Automation feedback testing"
        )

    # =====================================================
    # ABOUT APP
    # =====================================================



    @tc(
        "TC-0003",
        "Validate application version details post - installation"
    )
    def test_TC_0003_validate_application_version_details_post_installation(
            self,
            driver
    ):

        page = AboutAppPage(driver)

        page.perform_about_app_flow()

    # =====================================================
    # LOGOUT
    # =====================================================

    @tc(
        "TC-0059",
        "Verify logout and login with a different mobile number"
    )
    def test_TC_CUSTOM_005_verify_user_logout_functionality(
            self,
            driver
    ):

        page = LogoutPage(driver)

        page.logout()