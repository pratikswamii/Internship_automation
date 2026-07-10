from appium.webdriver.common.appiumby import (
    AppiumBy
)


class AboutAppLocators:

    # =====================================================
    # ABOUT APP OPTION
    # =====================================================

    ABOUT_APP_OPTION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("About App")'
    )

    # =====================================================
    # APP VERSION
    # =====================================================

    APP_VERSION_OPTION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().textContains("App Version")'
    )

    APP_VERSION_TEXT = (
        AppiumBy.CLASS_NAME,
        "android.widget.TextView"
    )

    # =====================================================
    # LEGAL OPTION
    # =====================================================

    LEGAL_OPTION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Legal")'
    )