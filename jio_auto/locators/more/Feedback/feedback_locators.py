from appium.webdriver.common.appiumby import (
    AppiumBy
)


class FeedbackLocators:

    # =====================================================
    # FEEDBACK OPTION
    # =====================================================

    FEEDBACK_OPTION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Feedback")'
    )

    # =====================================================
    # FEEDBACK INPUT
    # =====================================================

    FEEDBACK_INPUT = (
        AppiumBy.CLASS_NAME,
        "android.widget.EditText"
    )

    # =====================================================
    # SUBMIT BUTTON
    # =====================================================

    SUBMIT_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Submit"
    )

    # =====================================================
    # SUCCESS MESSAGE
    # =====================================================

    SUCCESS_MESSAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Thanks for sharing your feedback!")'
    )

    # =====================================================
    # CLOSE BUTTON
    # =====================================================

    CLOSE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Close"
    )