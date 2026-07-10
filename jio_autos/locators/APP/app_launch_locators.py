from appium.webdriver.common.appiumby import AppiumBy


class AppLaunchLocators:

    NO_INTERNET_MESSAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("No internet connection")'
    )

    RETRY_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Retry")'
    )