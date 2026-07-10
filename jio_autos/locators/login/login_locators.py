from appium.webdriver.common.appiumby import (
    AppiumBy
)


class LoginLocators:

    # =====================================================
    # MOBILE NUMBER
    # =====================================================

    MOBILE_INPUT = (
        AppiumBy.XPATH,
        '//android.widget.EditText[@content-desc="Enter your mobile number"]'
    )

    # =====================================================
    # GET OTP
    # =====================================================

    GET_OTP_BUTTON = (
        AppiumBy.XPATH,
        '//android.widget.Button[@content-desc="Get OTP"]'
    )

    # =====================================================
    # INVALID OTP POPUP
    # =====================================================

    OOPS_POPUP = (
        AppiumBy.XPATH,
        '//android.view.View[@content-desc="Modal Content"]/android.view.View[2]/android.view.View/android.view.View[2]/android.view.View[1]'
    )

    OK_BUTTON = (
        AppiumBy.XPATH,
        '//android.widget.Button[@content-desc="Ok"]'
    )

    # =====================================================
    # RESEND OTP
    # =====================================================

    RESEND_OTP_BUTTON = (
        AppiumBy.XPATH,
        '//android.widget.Button[@content-desc="Resend OTP"]'
    )

    # =====================================================
    # SUBMIT OTP
    # =====================================================

    SUBMIT_BUTTON = (
        AppiumBy.XPATH,
        '//android.widget.Button[@content-desc="Submit"]'
    )

    # =====================================================
    # TUTORIAL
    # =====================================================

    NEXT_BUTTON = (
        AppiumBy.XPATH,
        '//android.widget.Button[@content-desc="Next"]'
    )

    DONE_BUTTON = (
        AppiumBy.XPATH,
        '//android.widget.Button[@content-desc="Done"]'
    )

    GET_STARTED_BUTTON = (
        AppiumBy.XPATH,
        '//android.widget.Button[@content-desc="Get Started"]'
    )

    # =====================================================
    # HOME PAGE
    # =====================================================

    HOME_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Home"
    )