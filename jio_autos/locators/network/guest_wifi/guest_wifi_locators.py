from appium.webdriver.common.appiumby import (
    AppiumBy
)


class GuestWiFiLocators:

    GUEST_WIFI_CARD = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Guest WiFi")'
    )

    EDIT_WIFI_NAME_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "edit wifi name"
    )



    SUCCESS_MESSAGE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Success!")'
    )

    GUEST_WIFI_NAME_INPUT = (
        AppiumBy.ACCESSIBILITY_ID,
        'WiFi Name'
    )

    SAVE_WIFI_NAME_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        'edit wifi name save button'
    )

    CHANGE_PASSWORD_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "change password edit button"
    )

    PASSWORD_INPUT = (
        AppiumBy.ACCESSIBILITY_ID,
        "Enter the password"
    )

    CONFIRM_PASSWORD_INPUT = (
        AppiumBy.ACCESSIBILITY_ID,
        'Confirm Password'
    )


    SAVE_PASSWORD_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Save")'
    )



    # =====================================================
    # HOME TAB
    # =====================================================

    HOME_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Home"
    )

