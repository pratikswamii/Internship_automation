from appium.webdriver.common.appiumby import (
    AppiumBy
)


class SpeedTestLocators:

    # =====================================================
    # SPEED TEST TILE
    # =====================================================

    SPEED_TEST_TILE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Speed Test")'
    )

    # =====================================================
    # DEVICE DROPDOWN
    # =====================================================

    DEVICE_DROPDOWN = (
        AppiumBy.ACCESSIBILITY_ID,
        "Speed_Test_DropDown"
    )

    # =====================================================
    # TEST ROUTER SPEED BUTTON
    # =====================================================

    TEST_ROUTER_SPEED_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        'Test router speed'
    )

    # =====================================================
    # DOWNLOAD SPEED VALUE
    # =====================================================

    DOWNLOAD_SPEED = (
        AppiumBy.XPATH,
        '(//android.widget.TextView[@text="--"])[1]'
    )

    # =====================================================
    # UPLOAD SPEED VALUE
    # =====================================================

    UPLOAD_SPEED = (
        AppiumBy.XPATH,
        '(//android.widget.TextView[@text="--"])[2]'
    )

    # =====================================================
    # HOME TAB
    # =====================================================

    HOME_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Home"
    )

    # =====================================================
    # NETWORK TAB
    # =====================================================

    NETWORK_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Network"
    )