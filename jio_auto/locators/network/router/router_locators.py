from appium.webdriver.common.appiumby import (
    AppiumBy
)


class RouterLocators:

    # =====================================================
    # ROUTER PAGE TITLE
    # =====================================================

    ROUTER_TITLE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Jio Router")'
    )

    # =====================================================
    # DEVICE DETAILS LABEL
    # =====================================================

    DEVICE_DETAILS = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Device Details")'
    )

    # =====================================================
    # SERIAL NUMBER
    # =====================================================

    SERIAL_NUMBER = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Serial Number")'
    )

    # =====================================================
    # MAC ADDRESS
    # =====================================================

    MAC_ADDRESS = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("MAC Address")'
    )

    # =====================================================
    # FIRMWARE VERSION
    # =====================================================

    FIRMWARE_VERSION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Firmware Version")'
    )

    # =====================================================
    # IPV4 ADDRESS
    # =====================================================

    IPV4_ADDRESS = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("IPv4 Address")'
    )

    # =====================================================
    # IPV6 ADDRESS
    # =====================================================

    IPV6_ADDRESS = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("IPv6 Address")'
    )

    # =====================================================
    # BACK BUTTON
    # =====================================================

    BACK_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Back"
    )