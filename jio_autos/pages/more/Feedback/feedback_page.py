from locators.more.Feedback.feedback_locators import FeedbackLocators
from pages.more.more_home_page import (
    MoreHomePage
)




class FeedbackPage(MoreHomePage):

    # =====================================================
    # OPEN FEEDBACK
    # =====================================================

    def open_feedback(self):

        self.open_more_tab()

        self.click(
            FeedbackLocators
            .FEEDBACK_OPTION
        )

        self.sleep(3)

        self.logger.info(
            "Opened Feedback page"
        )

    # =====================================================
    # ENTER FEEDBACK
    # =====================================================

    def enter_feedback_message(
            self,
            feedback_message
    ):

        input_box = self.wait_for_element(
            FeedbackLocators
            .FEEDBACK_INPUT
        )

        input_box.send_keys(
            feedback_message
        )

        self.logger.info(
            f"Entered feedback: "
            f"{feedback_message}"
        )

    # =====================================================
    # SUBMIT FEEDBACK
    # =====================================================

    def submit_feedback(self):
        self.click(
            FeedbackLocators
            .SUBMIT_BUTTON
        )

        self.logger.info(
            "Clicked Submit button"
        )

        self.sleep(5)

    # =====================================================
    # CLOSE SUCCESS POPUP
    # =====================================================

    def close_success_popup(self):
        self.click(
            FeedbackLocators
            .CLOSE_BUTTON
        )

        self.sleep(2)

        self.logger.info(
            "Closed success popup"
        )

    # =====================================================
    # COMPLETE FEEDBACK FLOW
    # =====================================================

    def perform_feedback_flow(
            self,
            feedback_message
    ):

        self.open_feedback()

        self.enter_feedback_message(
            feedback_message
        )

        self.submit_feedback()

        self.close_success_popup()

        self.return_home_page()

        self.logger.info(
            "Feedback flow completed"
        )