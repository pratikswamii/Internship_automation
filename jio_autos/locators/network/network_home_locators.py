from appium.webdriver.common.appiumby import AppiumBy


class NetworkHomeLocators:

    # =========================================================
    # BOTTOM NAVIGATION
    # =========================================================

    NETWORK_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Network"
    )

    # =========================================================
    # JIO ROUTER SECTION
    # =========================================================

    JIO_ROUTER_TILE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Jio Router")'
    )

    ROUTER_STATUS = (
        AppiumBy.ACCESSIBILITY_ID,
        "router_status"
    )

    # =========================================================
    # MY WIFI SECTION
    # =========================================================

    NETWORK_SECURITY_TILE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Network Security")'
    )

    WIFI_TILE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("WiFi")'
    )

    SPEED_TEST_TILE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Speed Test")'
    )

    DEVICES_TILE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Devices")'
    )

    GUEST_WIFI_TILE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Guest WiFi")'
    )

    REBOOT_TILE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Reboot")'
    )

    RUN_DIAGNOSTICS_TILE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Run Diagnostics")'
    )
    HOME_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Home"
    )

