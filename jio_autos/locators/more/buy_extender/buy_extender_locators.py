from appium.webdriver.common.appiumby import (
    AppiumBy
)


class BuyExtenderLocators:

    BUY_EXTENDER_OPTION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Buy Extender")'
    )