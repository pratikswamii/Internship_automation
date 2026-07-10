from appium.webdriver.common.appiumby import (
    AppiumBy
)


class RebootLocators:

    # =====================================================
    # REBOOT TILE
    # =====================================================

    REBOOT_TILE = (
        AppiumBy.XPATH,
        '//android.widget.TextView[@text="Reboot"]'
    )

    # =====================================================
    # YES, REBOOT BUTTON
    # =====================================================

    YES_REBOOT_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Yes, Reboot")'
    )

    # =====================================================
    # REBOOT SUCCESS MESSAGE
    # =====================================================

    REBOOT_SUCCESS_MESSAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().textContains("rebooted")'
    )

    # =====================================================
    # HOME TAB
    # =====================================================

    HOME_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Home"
    )