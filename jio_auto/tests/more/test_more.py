from pages.more.About_App.About_App_page import AboutAppPage
from pages.more.FAQ.FAQ_page import FAQsPage
from pages.more.Feedback.feedback_page import FeedbackPage
from pages.more.IoT_onboarding.IoT_onboarding_page import IoTOnboardingPage
from pages.more.Logout.logout_page import LogoutPage
from pages.more.buy_extender.buy_extender_page import (
    BuyExtenderPage
)
from pages.more.help_support.help_support_page import HelpSupportPage


class TestMore:

    def test_buy_extender(
            self,
            driver
    ):

        page = BuyExtenderPage(driver)

        page.open_buy_extender()

    def test_iot_onboarding(
            self,
            driver
    ):

        page = IoTOnboardingPage(driver)

        page.open_iot_onboarding()

    def test_help_support(
            self,
            driver
    ):

        page = HelpSupportPage(driver)

        page.open_help_support()

    def test_faqs(
            self,
            driver
    ):

        page = FAQsPage(driver)

        page.open_faqs()

    def test_feedback(
            self,
            driver
    ):
        page = FeedbackPage(driver)

        page.perform_feedback_flow(
            feedback_message=
            "Automation feedback testing"
        )

    def test_about_app(
            self,
            driver
    ):
        page = AboutAppPage(driver)

        page.perform_about_app_flow()

    def test_logout(
            self,
            driver
    ):

        page = LogoutPage(driver)

        page.logout()