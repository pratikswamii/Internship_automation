from appium.webdriver.common.appiumby import (
    AppiumBy
)


class LogoutLocators:

    LOGOUT_OPTION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Logout")'
    )
    LOGOUT_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Yes, Logout"
    )