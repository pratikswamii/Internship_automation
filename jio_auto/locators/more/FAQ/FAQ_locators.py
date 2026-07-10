from appium.webdriver.common.appiumby import (
    AppiumBy
)


class FAQsLocators:

    FAQS_OPTION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("FAQ\'s")'
    )