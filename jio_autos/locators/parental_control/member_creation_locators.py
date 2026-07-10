from appium.webdriver.common.appiumby import (
    AppiumBy
)


class ParentalControlLocators:

    # =====================================================
    # PARENTAL CONTROL HOME
    # =====================================================

    PARENTAL_CONTROL_TILE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Parental Control")'
    )

    HOME_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Home"
    )

    # =====================================================
    # MEMBER CREATION
    # =====================================================

    GET_STARTED_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Get Started"
    )

    ADD_MEMBER_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().descriptionContains("addNewMemberBtn")'
    )

    MEMBER_NAME_INPUT = (
        AppiumBy.ACCESSIBILITY_ID,
        "Name"
    )

    DOB_CONTAINER = (
        AppiumBy.ACCESSIBILITY_ID,
        "dateInputField"
    )

    CONFIRM_DOB_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Tap to Confirm"
    )

    CHANGE_ACCESS_PROFILE_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Change access profile")'
    )

    SAVE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Save"
    )

    DONE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Done"
    )

    ADD_MORE_MEMBER_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Add More Member"
    )

    # =====================================================
    # ASSIGN DEVICES
    # =====================================================

    DEVICE_NAME_TEXTS = (
        AppiumBy.XPATH,
        '//android.widget.TextView'
    )

    DEVICE_CHECKBOX = (
        AppiumBy.CLASS_NAME,
        'android.widget.CheckBox'
    )

    CONFIRM_ASSIGN_DEVICE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        'Confirm'
    )



    SKIP_AND_SAVE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        'Skip and save'
    )

    # =====================================================
    # PROFILE SETTINGS
    # =====================================================

    PAUSE_INTERNET_TOGGLE = (
        AppiumBy.ACCESSIBILITY_ID,
        "timeout_toggle"
    )

    ASSIGN_DEVICE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Assign Device"
    )

    REMOVE_MEMBER_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Remove Member"
    )

    CHANGE_PROFILE_TYPE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Change Access Profile"
    )

    # =====================================================
    # BLOCK INTERNET
    # =====================================================

    BLOCK_INTERNET_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Block Internet"
    )

    ADD_SCHEDULE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Add Schedule"
    )

    # =====================================================
    # BLOCK CONTENT
    # =====================================================

    BLOCK_CONTENT_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Block Content"
    )

    BLOCK_APPS_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Apps"
    )

    BLOCK_WEBSITES_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Websites"
    )

    # =====================================================
    # SUCCESS / POPUPS
    # =====================================================

    SUCCESS_POPUP = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().textContains("Success")'
    )

    OK_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "OK"
    )

    # =====================================================
    # DUPLICATE USERNAME POPUP
    # =====================================================

    UNABLE_TO_PROCEED_TITLE = (
        AppiumBy.ACCESSIBILITY_ID,
        "Unable to proceed"
    )

    UNABLE_TO_PROCEED_DIALOG = (
        AppiumBy.ACCESSIBILITY_ID,
        "Unable to proceed dialog"
    )

    UNABLE_TO_PROCEED_OK_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Ok"
    )

    FIRST_ASSIGNED_DEVICE_CARD=(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.view.View").instance(22)'
    )
    UNASSIGN_DEVICE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "UnAssignDevice"
    )

    CONTINUE_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Continue"
    )