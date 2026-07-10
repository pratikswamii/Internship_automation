from appium.webdriver.common.appiumby import (
    AppiumBy
)


class HelpSupportLocators:

    HELP_SUPPORT_OPTION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Help and Support")'
    )