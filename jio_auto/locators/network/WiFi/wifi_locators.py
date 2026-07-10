from appium.webdriver.common.appiumby import (
    AppiumBy
)


class WiFiLocators:

    # =====================================================
    # WIFI TILE
    # =====================================================

    WIFI_TILE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("WiFi")'
    )

    # =====================================================
    # EDIT WIFI NAME
    # =====================================================

    EDIT_WIFI_NAME_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Unlabelled Icon").instance(1)'
    )

    WIFI_NAME_INPUT = (
        AppiumBy.ACCESSIBILITY_ID,
        "WiFi Name"
    )

    # =====================================================
    # CHANGE PASSWORD
    # =====================================================

    CHANGE_PASSWORD_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Unlabelled Icon").instance(2)'
    )

    PASSWORD_INPUT = (
        AppiumBy.ACCESSIBILITY_ID,
        "Enter the password"

    )

    CONFIRM_PASSWORD_INPUT = (
        AppiumBy.ACCESSIBILITY_ID,
        "Confirm Password"
    )

    # =====================================================
    # SAVE BUTTON
    # =====================================================

    SAVE_WIFINAME_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        'edit wifi name save button'
    )
    SAVE_CHANGEPASSWORD_BUTTON=(
        AppiumBy.ACCESSIBILITY_ID,
        'Save'
    )

    OK_BUTTON = (
        AppiumBy.XPATH,
        '//android.widget.Button[@content-desc="OK"]'
    )

    # =====================================================
    # HOME TAB
    # =====================================================

    HOME_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Home"
    )