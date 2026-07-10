from appium.webdriver.common.appiumby import (
    AppiumBy
)


class MemberManagementLocators:

    # =====================================================
    # MEMBER DETAILS PAGE
    # =====================================================

    EDIT_MEMBER_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Unlabelled Icon"
    )

    # =====================================================
    # OPTIONS BOTTOM SHEET
    # =====================================================

    OPTIONS_TITLE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().textContains("Options")'
    )

    # =====================================================
    # RENAME MEMBER
    # =====================================================

    RENAME_INPUT_FIELD = (
        AppiumBy.CLASS_NAME,
        "android.widget.EditText"
    )

    SAVE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Save"
    )

    # =====================================================
    # PROFILE TYPE
    # =====================================================

    CONTINUE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Continue"
    )

    CONFIRM_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Confirm"
    )

    # =====================================================
    # RESTRICTED CATEGORIES
    # =====================================================

    OK_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Ok"
    )

    # =====================================================
    # REMOVE MEMBER
    # =====================================================

    REMOVE_CONFIRM_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Remove"
    )