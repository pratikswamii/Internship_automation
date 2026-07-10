from appium.webdriver.common.appiumby import AppiumBy


class BlockInternetLocators:

    # =========================
    # Entry Navigation
    # =========================

    BLOCK_INTERNET = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Block Internet")'
    )

    ADD_SCHEDULE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Add Schedule")'
    )

    # =========================
    # Schedule Form
    # =========================

    SCHEDULE_NAME_INPUT = (
        AppiumBy.ACCESSIBILITY_ID,
        "Name"
    )

    CUSTOM_DURATION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Custom")'
    )

    SLEEP_TIME_DURATION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Sleep Time")'
    )

    STUDY_TIME_DURATION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Study Time")'
    )

    START_TIME = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Start time")'
    )

    END_TIME = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("End time")'
    )

    NEXT_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Next"
    )

    CONFIRM_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "confirm_button"
    )

    SAVE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Save"
    )

    # =========================
    # Days Section
    # =========================

    ALL_DAYS_TOGGLE = (
        AppiumBy.ACCESSIBILITY_ID,
        "ToggleButton"
    )

    DAYS_LABEL = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Days")'
    )

    # Dynamic weekday locator
    DAY_BY_TEXT = (
        AppiumBy.XPATH,
        '//android.widget.TextView[@text="{day}"]'
    )

    # =========================
    # Success Message
    # =========================

    SUCCESS_MESSAGE = (
        AppiumBy.XPATH,
        "//*[contains(@text,'Success')]"
    )

    # =========================
    # Created Schedule Verification
    # =========================

    SCHEDULE_NAME_TEXT = (
        AppiumBy.ACCESSIBILITY_ID,
        "Name"

    )

    MORE_ICON = (
        AppiumBy.ACCESSIBILITY_ID,
        "more icon"
    )

    # =========================
    # Optional Error Handling
    # =========================

    ERROR_POPUP = (
        AppiumBy.XPATH,
        "//*[contains(@text,'error') or contains(@text,'Error')]"
    )

    OK_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("OK")'
    )

    CANCEL_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Cancel")'
    )



    # edit schedule and delete

    # ==================================
    # Edit Schedule Screen
    # ==================================

    EDIT_SCHEDULE_NAME_INPUT = (
        AppiumBy.ACCESSIBILITY_ID,
        "Name"
    )

    EDIT_SCHEDULE_SAVE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Save"
    )

    EDIT_OPTION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Edit")'
    )

    # ==================================
    # Duration Types
    # ==================================

    CUSTOM_DURATION_EDIT = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Custom")'
    )

    SLEEP_TIME_DURATION_EDIT = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Sleep Time")'
    )

    STUDY_TIME_DURATION_EDIT = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Study Time")'
    )


    # ==================================
    # Delete Schedule
    # ==================================

    DELETE_CONFIRM_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Delete"
    )

    DELETE_POPUP_TITLE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Delete schedule")'
    )

    DELETE_OPTION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Delete")'
    )

    EDIT_TEXT = (
        AppiumBy.ACCESSIBILITY_ID,
        "Name"
    )

    DELETE_TEXT = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Delete")'
    )