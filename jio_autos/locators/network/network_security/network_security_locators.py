from appium.webdriver.common.appiumby import AppiumBy


class NetworkSecurityLocators:

    NETWORK_SECURITY_TOGGLE = (
        AppiumBy.XPATH,
        "//android.widget.ScrollView//android.view.View[2]/android.view.View[2]"
    )

    DISABLE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Disable"
    )

    HOME_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Home"
    )

    NETWORK_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Network"
    )