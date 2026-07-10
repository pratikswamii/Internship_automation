from appium.webdriver.common.appiumby import (
    AppiumBy
)


class IoTOnboardingLocators:

    IOT_OPTION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("IoT Onboarding Mode")'
    )