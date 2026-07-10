from appium.webdriver.common.appiumby import (
    AppiumBy
)


class ProfileSettingsLocators:

    # =====================================================
    # PROFILE SETTINGS
    # =====================================================

    PAUSE_INTERNET_TOGGLE = (
        AppiumBy.ACCESSIBILITY_ID,
        "timeout_toggle"
    )

    # =====================================================
    # COMMON BUTTONS
    # =====================================================

    CONFIRM_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Confirm"
    )

    SAVE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Save"
    )

    CANCEL_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Cancel"
    )

    DONE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Done"
    )

    # =====================================================
    # BLOCK INTERNET
    # =====================================================

    BLOCK_INTERNET_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().textContains("Block internet")'
    )

    ADD_SCHEDULE_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().textContains("Add Schedule")'
    )

    SCHEDULE_NAME_INPUT = (
        AppiumBy.CLASS_NAME,
        "android.widget.EditText"
    )

    START_TIME_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().textContains("Start")'
    )

    END_TIME_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().textContains("End")'
    )

    SET_TIME_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Set time"
    )

    # =====================================================
    # BLOCK CONTENT
    # =====================================================

    BLOCK_CONTENT_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().textContains("Block content")'
    )

    APPS_TAB = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().textContains("Apps")'
    )

    WEBSITES_TAB = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().textContains("Websites")'
    )

    WEBSITE_INPUT = (
        AppiumBy.CLASS_NAME,
        "android.widget.EditText"
    )

    ADD_WEBSITE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Add"
    )

    # =====================================================
    # DEVICE ASSIGNMENT
    # =====================================================

    ASSIGN_DEVICE_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().textContains("Assign device")'
    )

    DEVICE_CHECKBOX = (
        AppiumBy.CLASS_NAME,
        "android.widget.CheckBox"
    )

    # =====================================================
    # GENERIC TEXT VIEWS
    # =====================================================

    TEXT_VIEW = (
        AppiumBy.CLASS_NAME,
        "android.widget.TextView"
    )

    SWITCH_WIDGET = (
        AppiumBy.CLASS_NAME,
        "android.widget.Switch"
    )

    # =====================================================
    # POPUPS
    # =====================================================

    ASSIGN_DEVICE_POPUP = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().textContains("Assign device")'
    )

    ERROR_POPUP = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().textContains("Error")'
    )

    OK_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Ok"
    )