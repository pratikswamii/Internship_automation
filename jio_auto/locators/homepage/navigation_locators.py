from appium.webdriver.common.appiumby import AppiumBy


class NavigationLocators:

    HOME_PAGE = (
        AppiumBy.ACCESSIBILITY_ID,
        "Jio Router"
    )
    HOME_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Home"
    )

    MODULES = {

        "jio_router": (
            AppiumBy.ACCESSIBILITY_ID,
            "Jio Router"
        ),

        "plus_icon": (
            AppiumBy.ACCESSIBILITY_ID,
            "Add Device icon"
        ),

        "bell_icon": (
            AppiumBy.ACCESSIBILITY_ID,
            "Notification Icon"
        ),

        "guest_wifi": (
            AppiumBy.XPATH,
            '//android.widget.TextView[@text="Guest WiFi"]'
        ),

        "stb_remote": (
            AppiumBy.XPATH,
            '//android.widget.TextView[@text="STB remote"]'
        ),

        "reboot": (
            AppiumBy.XPATH,
            '//android.widget.TextView[@text="Reboot"]'
        ),

        "block_access": (
            AppiumBy.XPATH,
            '//android.widget.TextView[@text="Block access"]'
        ),

        "parental_control": (
            AppiumBy.XPATH,
            '//android.widget.TextView[@text="Parental control"]'
        ),

        "smart_devices": (
            AppiumBy.ACCESSIBILITY_ID,
            "Smart devices"
        ),

        "network": (
            AppiumBy.ACCESSIBILITY_ID,
            "Network"
        ),

        "more": (
            AppiumBy.ACCESSIBILITY_ID,
            "More"
        )
    }
