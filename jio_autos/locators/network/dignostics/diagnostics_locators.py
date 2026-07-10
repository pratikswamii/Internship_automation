from appium.webdriver.common.appiumby import (
    AppiumBy
)


class RunDiagnosticsLocators:

    # =====================================================
    # RUN DIAGNOSTICS TILE
    # =====================================================

    RUN_DIAGNOSTICS_TILE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Run Diagnostics")'
    )



    # =====================================================
    # RUN DIAGNOSTICS BUTTON
    # =====================================================

    RUN_DIAGNOSTICS_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "button Run diagnostics"
    )

    # =====================================================
    # BACK BUTTON
    # =====================================================

    BACK_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Back"
    )

    # =====================================================
    # HOME TAB
    # =====================================================

    HOME_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Home"
    )