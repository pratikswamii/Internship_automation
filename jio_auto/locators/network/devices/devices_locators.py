from appium.webdriver.common.appiumby import (
    AppiumBy
)


class DevicesLocators:

    # =====================================================
    # DEVICES TILE
    # =====================================================

    DEVICES_TILE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Devices")'
    )

    # =====================================================
    # TABS
    # =====================================================

    ONLINE_TAB = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Online")'
    )

    OFFLINE_TAB = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Offline")'
    )

    ALL_TAB = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("All")'
    )

    # =====================================================
    # DEVICE LIST
    # =====================================================

    DEVICE_NAMES = (
        AppiumBy.CLASS_NAME,
        "android.widget.TextView"
    )



    # =====================================================
    # EDIT DEVICE NAME
    # =====================================================

    EDIT_DEVICE_NAME_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().description("Unlabelled Icon")'
    )

    DEVICE_NAME_INPUT = (
        AppiumBy.ACCESSIBILITY_ID,
        "Device Name"
    )

    SAVE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Save"
    )

    # =====================================================
    # BLOCK INTERNET
    # =====================================================

    BLOCK_INTERNET_TOGGLE = (
        AppiumBy.ACCESSIBILITY_ID,
        "ToggleButton"
    )

    # =====================================================
    # ASSIGN MEMBER
    # =====================================================

    ASSIGN_TO_MEMBER_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Assign to Member"
    )

    JIO_MEMBER = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Jio")'
    )

    CONFIRM_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Confirm"
    )

    # =====================================================
    # UNASSIGN DEVICE
    # =====================================================

    UNASSIGN_DEVICE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Unassign Device"
    )

    CONTINUE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Continue"
    )

    # =====================================================
    # HOME TAB
    # =====================================================

    HOME_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Home"
    )

    # =====================================================
    # ERROR POPUP
    # =====================================================

    CANCEL_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Cancel"
    )