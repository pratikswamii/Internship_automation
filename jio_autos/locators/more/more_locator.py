from appium.webdriver.common.appiumby import (
    AppiumBy
)


class MoreLocators:

    MORE_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "More"
    )

    HOME_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Back"
    )
